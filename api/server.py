"""
API Server untuk Google Sheets Add-on
Menyediakan endpoints /v1/plan, /v1/sessions/{id}, /v1/respond
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import uuid
import time
import os
import yaml
from typing import Dict, Any, Optional
import logging
from datetime import datetime

# Import backend factory
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from agent.backends.backend_factory import BackendFactory
from agent.config.config_loader import load_config


class APIServer:
    """
    API Server untuk Google Sheets Add-on backend
    """
    
    def __init__(self, config_path: str = None):
        """
        Inisialisasi API Server
        
        Args:
            config_path: Path ke file konfigurasi
        """
        self.app = Flask(__name__)
        
        # Load konfigurasi
        if config_path:
            self.config = load_config(config_path)
        else:
            # Default config untuk development
            self.config = {
                'Agent': {'backend': 'plan_only'},
                'LLM_Strategy': {'primary': 'Gemini', 'enable_fallback': True}
            }
        
        # Setup CORS untuk Apps Script
        CORS(self.app, origins=['https://script.google.com'])
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Session storage (in-memory untuk development)
        self.sessions = {}
        
        # Setup backend
        self.backend = BackendFactory.create_backend(self.config.get('Agent', {}))
        
        # Register routes
        self._register_routes()
    
    def _register_routes(self):
        """Register API routes"""
        
        @self.app.route('/v1/plan', methods=['POST'])
        def plan():
            """
            POST /v1/plan - Buat sesi perencanaan baru
            """
            try:
                # Validate request
                data = request.get_json()
                if not data:
                    return jsonify({
                        'error': {
                            'code': 'INVALID_INPUT',
                            'message': 'Request body harus berupa JSON'
                        }
                    }), 400
                
                # Required fields
                instruction = data.get('instruction')
                spreadsheet_id = data.get('spreadsheetId')
                
                if not instruction or not spreadsheet_id:
                    return jsonify({
                        'error': {
                            'code': 'INVALID_INPUT',
                            'message': 'Field instruction dan spreadsheetId wajib diisi'
                        }
                    }), 400
                
                # Generate session
                session_id = str(uuid.uuid4())
                request_id = str(uuid.uuid4())
                
                # Log request
                self.logger.info(f"Plan request - sessionId: {session_id}, requestId: {request_id}")
                
                # Create session
                session = {
                    'sessionId': session_id,
                    'status': 'processing',
                    'instruction': instruction,
                    'spreadsheetId': spreadsheet_id,
                    'sheetContext': data.get('sheetContext'),
                    'locale': data.get('locale', 'id-ID'),
                    'timezone': data.get('timezone', 'Asia/Jakarta'),
                    'userIdHash': data.get('userIdHash'),
                    'createdAt': datetime.now().isoformat(),
                    'messages': [],
                    'requestId': request_id
                }
                
                self.sessions[session_id] = session
                
                # Start planning (async simulation)
                self._process_planning(session_id)
                
                return jsonify({
                    'sessionId': session_id,
                    'status': 'processing',
                    'message': 'Perencanaan dimulai. Gunakan GET /v1/sessions/{id} untuk cek status.'
                })
                
            except Exception as e:
                self.logger.error(f"Error in /v1/plan: {str(e)}")
                return jsonify({
                    'error': {
                        'code': 'LLM_ERROR',
                        'message': f'Terjadi kesalahan: {str(e)}'
                    }
                }), 500
        
        @self.app.route('/v1/sessions/<session_id>', methods=['GET'])
        def get_session(session_id: str):
            """
            GET /v1/sessions/{id} - Polling status sesi
            """
            try:
                session = self.sessions.get(session_id)
                if not session:
                    return jsonify({
                        'error': {
                            'code': 'INVALID_INPUT',
                            'message': f'Session {session_id} tidak ditemukan'
                        }
                    }), 404
                
                # Build response
                response = {
                    'sessionId': session_id,
                    'status': session['status']
                }
                
                # Add messages if any
                if session.get('messages'):
                    response['messages'] = session['messages']
                
                # Add actions if completed
                if session['status'] == 'completed' and session.get('actions'):
                    response['actions'] = session['actions']
                
                # Add clarification question if needed
                if session['status'] == 'needs_clarification' and session.get('clarificationQuestion'):
                    response['clarificationQuestion'] = session['clarificationQuestion']
                
                # Add error if failed
                if session['status'] == 'failed' and session.get('error'):
                    response['error'] = session['error']
                
                return jsonify(response)
                
            except Exception as e:
                self.logger.error(f"Error in /v1/sessions/{session_id}: {str(e)}")
                return jsonify({
                    'error': {
                        'code': 'LLM_ERROR',
                        'message': f'Terjadi kesalahan: {str(e)}'
                    }
                }), 500
        
        @self.app.route('/v1/respond', methods=['POST'])
        def respond():
            """
            POST /v1/respond - Kirim jawaban klarifikasi
            """
            try:
                data = request.get_json()
                if not data:
                    return jsonify({
                        'error': {
                            'code': 'INVALID_INPUT',
                            'message': 'Request body harus berupa JSON'
                        }
                    }), 400
                
                session_id = data.get('sessionId')
                answer = data.get('answer')
                
                if not session_id or not answer:
                    return jsonify({
                        'error': {
                            'code': 'INVALID_INPUT',
                            'message': 'Field sessionId dan answer wajib diisi'
                        }
                    }), 400
                
                session = self.sessions.get(session_id)
                if not session:
                    return jsonify({
                        'error': {
                            'code': 'INVALID_INPUT',
                            'message': f'Session {session_id} tidak ditemukan'
                        }
                    }), 404
                
                if session['status'] != 'needs_clarification':
                    return jsonify({
                        'error': {
                            'code': 'INVALID_INPUT',
                            'message': f'Session {session_id} tidak membutuhkan klarifikasi'
                        }
                    }), 400
                
                # Add user response to messages
                session['messages'].append({
                    'role': 'user',
                    'content': answer
                })
                
                # Continue processing
                session['status'] = 'processing'
                self._process_planning(session_id, continue_from_clarification=True)
                
                return jsonify({
                    'sessionId': session_id,
                    'status': 'processing',
                    'message': 'Jawaban diterima. Melanjutkan perencanaan...'
                })
                
            except Exception as e:
                self.logger.error(f"Error in /v1/respond: {str(e)}")
                return jsonify({
                    'error': {
                        'code': 'LLM_ERROR',
                        'message': f'Terjadi kesalahan: {str(e)}'
                    }
                }), 500
        
        @self.app.route('/v1/health', methods=['GET'])
        def health():
            """Health check endpoint"""
            return jsonify({
                'status': 'healthy',
                'backend': self.backend.backend_type,
                'timestamp': datetime.now().isoformat()
            })
    
    def _process_planning(self, session_id: str, continue_from_clarification: bool = False):
        """
        Proses perencanaan (simulasi untuk development)
        Dalam implementasi nyata, ini akan memanggil LLM
        
        Args:
            session_id: ID sesi
            continue_from_clarification: Apakah melanjutkan dari klarifikasi
        """
        try:
            session = self.sessions[session_id]
            
            # Simulasi delay processing
            time.sleep(1)
            
            # Simulasi planning dengan backend
            instruction = session['instruction']
            spreadsheet_id = session['spreadsheetId']
            
            # Open spreadsheet (planning mode)
            self.backend.open_spreadsheet(spreadsheet_id)
            
            # Simulasi actions berdasarkan instruction
            if 'buat sheet' in instruction.lower() or 'create sheet' in instruction.lower():
                self.backend.create_sheet('Sheet Baru')
            
            if 'tulis' in instruction.lower() or 'write' in instruction.lower():
                self.backend.write_range('A1:B2', [['Header1', 'Header2'], ['Data1', 'Data2']])
            
            if 'chart' in instruction.lower() or 'grafik' in instruction.lower():
                self.backend.create_chart({
                    'type': 'column',
                    'data_range': 'A1:B10',
                    'title': 'Sample Chart'
                })
            
            # Generate actions YAML
            actions_yaml = self.backend.get_actions_yaml()
            actions_dict = yaml.safe_load(actions_yaml)
            
            # Update session
            session['status'] = 'completed'
            session['actions'] = actions_dict
            session['messages'].append({
                'role': 'assistant',
                'content': f'Perencanaan selesai. {len(actions_dict["actions"])} aksi telah direncanakan.'
            })
            session['completedAt'] = datetime.now().isoformat()
            
            self.logger.info(f"Planning completed - sessionId: {session_id}, actions: {len(actions_dict['actions'])}")
            
        except Exception as e:
            # Handle error
            session = self.sessions[session_id]
            session['status'] = 'failed'
            session['error'] = {
                'code': 'PLAN_EMPTY',
                'message': f'Gagal membuat rencana: {str(e)}'
            }
            self.logger.error(f"Planning failed - sessionId: {session_id}, error: {str(e)}")


def create_app(config_path: str = None) -> Flask:
    """
    Factory function untuk membuat Flask app
    
    Args:
        config_path: Path ke file konfigurasi
        
    Returns:
        Flask app instance
    """
    server = APIServer(config_path)
    return server.app


# Development server
if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)