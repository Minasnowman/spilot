"""
Response Parser - Parse LLM response ke ActionPackage
Robust JSON extraction, validation, dan error handling
"""

import json
import re
import yaml
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)


class ResponseParser:
    """
    Parser untuk LLM responses
    Ekstrak JSON, validate schema, generate YAML preview
    """
    
    def __init__(self):
        """Initialize parser"""
        self.valid_operations = self._load_valid_operations()
    
    def _load_valid_operations(self) -> set:
        """
        Load valid operation names dari API_document.yaml
        Untuk sekarang hardcode, nanti baca dari file
        """
        return {
            # Data operations
            "Write", "Read", "CopyPaste", "CutPaste", "AutoFill", "Delete", "Clear",
            "SetHyperlink", "RemoveHyperlink",
            # Sheet management
            "CreateSheet", "DeleteSheet", "RenameSheet", "SwitchSheet", "DuplicateSheet", "MoveSheet",
            # Formatting
            "SetFormat", "SetDataType", "SetCellMerge", "UnmergeCells", "SetBorder",
            "SetBackgroundColor", "SetTextColor", "SetAlignment", "SetWrap",
            "SetColumnWidth", "SetRowHeight", "FreezeRow", "FreezeColumn",
            # Analysis
            "Sort", "Filter", "RemoveDuplicate", "Find", "Replace", "ReplaceAll",
            "InsertRow", "InsertColumn", "DeleteRow", "DeleteColumn",
            # Charts
            "CreateChart", "SetChartType", "SetChartTitle", "SetChartPosition",
            "AddDataLabels", "AddTrendline", "DeleteChart",
            # Pivot tables
            "CreatePivotTable", "AddPivotField", "SetPivotFilter", "RefreshPivotTable",
            "CreateChartFromPivotTable", "DeletePivotTable"
        }
    
    def parse(self, llm_response: str) -> Dict[str, Any]:
        """
        Parse LLM response menjadi structured data
        
        Args:
            llm_response: Raw response dari LLM
            
        Returns:
            Parsed dict dengan actions atau clarification
        """
        try:
            # Extract JSON dari response
            json_data = self._extract_json(llm_response)
            
            if not json_data:
                raise ValueError("No valid JSON found in response")
            
            # Check if clarification
            if 'clarification' in json_data and json_data['clarification']:
                return self._parse_clarification(json_data['clarification'])
            
            # Parse actions
            if 'actions' in json_data:
                return self._parse_actions(json_data)
            
            raise ValueError("Response must contain either 'actions' or 'clarification'")
            
        except Exception as e:
            logger.error(f"Failed to parse LLM response: {e}")
            logger.debug(f"Raw response: {llm_response}")
            raise
    
    def _extract_json(self, text: str) -> Optional[Dict]:
        """
        Extract JSON dari text (handle markdown code blocks, etc)
        
        Args:
            text: Raw text that may contain JSON
            
        Returns:
            Parsed JSON dict or None
        """
        # Try direct JSON parse
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
        
        # Try to find JSON in markdown code block
        patterns = [
            r'```json\s*(\{.*?\})\s*```',  # ```json { ... } ```
            r'```\s*(\{.*?\})\s*```',       # ``` { ... } ```
            r'(\{.*\})',                     # Plain { ... }
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group(1))
                except json.JSONDecodeError:
                    continue
        
        return None
    
    def _parse_clarification(self, clarification: Dict) -> Dict[str, Any]:
        """
        Parse clarification response
        
        Args:
            clarification: Clarification dict from LLM
            
        Returns:
            Structured clarification response
        """
        return {
            'status': 'needs_clarification',
            'clarification': {
                'question': clarification.get('question', 'Need more information'),
                'options': clarification.get('options', []),
                'context_needed': clarification.get('context_needed', [])
            }
        }
    
    def _parse_actions(self, data: Dict) -> Dict[str, Any]:
        """
        Parse actions response
        
        Args:
            data: Dict containing actions and safety
            
        Returns:
            Validated ActionPackage dict
        """
        actions = data.get('actions', [])
        
        # Validate actions
        validated_actions = []
        for action in actions:
            validated_action = self._validate_action(action)
            validated_actions.append(validated_action)
        
        # Parse safety
        safety = self._parse_safety(data.get('safety', {}), validated_actions)
        
        return {
            'status': 'completed',
            'actions': {
                'version': '1.0',
                'schemaVersion': '1.0',
                'actions': validated_actions,
                'safety': safety,
                'metadata': data.get('metadata', {})
            }
        }
    
    def _validate_action(self, action: Dict) -> Dict[str, Any]:
        """
        Validate single action
        
        Args:
            action: Action dict
            
        Returns:
            Validated action dict
        """
        # Required fields
        if 'id' not in action:
            raise ValueError("Action missing 'id' field")
        if 'name' not in action:
            raise ValueError(f"Action {action['id']} missing 'name' field")
        if 'args' not in action:
            raise ValueError(f"Action {action['id']} missing 'args' field")
        
        # Validate operation name
        if action['name'] not in self.valid_operations:
            logger.warning(f"Unknown operation: {action['name']}")
            # Don't raise, let backend handle
        
        # Ensure deps is list
        if 'deps' not in action:
            action['deps'] = []
        
        # Add description if missing
        if 'description' not in action:
            action['description'] = f"Execute {action['name']} operation"
        
        return action
    
    def _parse_safety(self, safety_data: Dict, actions: List[Dict]) -> Dict[str, Any]:
        """
        Parse and enhance safety information
        
        Args:
            safety_data: Safety dict from LLM
            actions: List of validated actions
            
        Returns:
            Enhanced safety dict
        """
        # Detect destructive operations
        destructive_ops = ['DeleteSheet', 'ClearAll', 'ReplaceAll', 'Delete', 'DeleteRange']
        detected_destructive = [
            action['name'] for action in actions
            if action['name'] in destructive_ops
        ]
        
        # Auto-set requiresConfirmation for destructive ops
        requires_confirmation = safety_data.get('requiresConfirmation', False)
        if detected_destructive:
            requires_confirmation = True
        
        # Determine risk level
        risk_level = safety_data.get('riskLevel', 'low')
        if detected_destructive:
            risk_level = 'high'
        elif any(action['name'] in ['Sort', 'Filter', 'ReplaceAll'] for action in actions):
            risk_level = 'medium'
        
        # Compile warnings
        warnings = list(safety_data.get('warnings', []))
        if detected_destructive:
            warnings.append("This operation includes destructive actions that cannot be undone")
        
        return {
            'requiresConfirmation': requires_confirmation,
            'riskLevel': risk_level,
            'potentialDestructiveOps': detected_destructive,
            'warnings': warnings
        }
    
    def generate_yaml_preview(self, action_package: Dict) -> str:
        """
        Generate YAML preview untuk UI display
        
        Args:
            action_package: ActionPackage dict
            
        Returns:
            YAML string
        """
        try:
            # Create simplified version untuk preview
            preview_data = {
                'version': action_package.get('version', '1.0'),
                'actions': [
                    {
                        'id': action['id'],
                        'name': action['name'],
                        'description': action.get('description', ''),
                        'args_summary': self._summarize_args(action['args'])
                    }
                    for action in action_package.get('actions', [])
                ],
                'safety': action_package.get('safety', {})
            }
            
            return yaml.dump(preview_data, default_flow_style=False, allow_unicode=True)
        except Exception as e:
            logger.error(f"Failed to generate YAML preview: {e}")
            return "# Error generating preview"
    
    def _summarize_args(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Summarize arguments untuk preview (truncate values, dll)
        
        Args:
            args: Full arguments dict
            
        Returns:
            Summarized args dict
        """
        summary = {}
        
        for key, value in args.items():
            if isinstance(value, str) and len(value) > 50:
                summary[key] = value[:47] + "..."
            elif isinstance(value, list) and len(value) > 5:
                summary[key] = f"[{len(value)} items]"
            else:
                summary[key] = value
        
        return summary
    
    def validate_dependencies(self, actions: List[Dict]) -> bool:
        """
        Validate action dependencies (no circular deps, valid IDs)
        
        Args:
            actions: List of actions
            
        Returns:
            True if valid
        """
        action_ids = {action['id'] for action in actions}
        
        for action in actions:
            for dep_id in action.get('deps', []):
                if dep_id not in action_ids:
                    logger.error(f"Invalid dependency: {dep_id} not found in actions")
                    return False
        
        # Check circular dependencies (simple DFS)
        visited = set()
        rec_stack = set()
        
        def has_cycle(action_id: str, adj_list: Dict) -> bool:
            visited.add(action_id)
            rec_stack.add(action_id)
            
            for dep_id in adj_list.get(action_id, []):
                if dep_id not in visited:
                    if has_cycle(dep_id, adj_list):
                        return True
                elif dep_id in rec_stack:
                    return True
            
            rec_stack.remove(action_id)
            return False
        
        # Build adjacency list
        adj_list = {action['id']: action.get('deps', []) for action in actions}
        
        for action_id in action_ids:
            if action_id not in visited:
                if has_cycle(action_id, adj_list):
                    logger.error("Circular dependency detected")
                    return False
        
        return True