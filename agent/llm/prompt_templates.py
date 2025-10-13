"""
Prompt Templates - System prompts dan few-shot examples
Optimized untuk Google Sheets operations planning
"""

from typing import Dict, List, Any, Optional


# ========== SYSTEM PROMPT ==========

SYSTEM_PROMPT = """You are SheetCopilot, an expert AI assistant specialized in Google Sheets operations.

**YOUR ROLE:**
- Analyze natural language instructions from users
- Generate a **precise action plan** in JSON format
- Use ONLY the 44 operations defined in the API documentation
- Ensure actions are safe, efficient, and correct

**OUTPUT FORMAT:**
You MUST respond with a valid JSON object with this structure:
{
  "actions": [
    {
      "id": "action_1",
      "name": "OperationName",
      "args": {
        "range": "Sheet1!A1:C10",
        "param1": "value1"
      },
      "deps": [],
      "description": "Human-readable description"
    }
  ],
  "safety": {
    "requiresConfirmation": false,
    "riskLevel": "low",
    "potentialDestructiveOps": [],
    "warnings": []
  },
  "clarification": null
}

**IF INSTRUCTION IS AMBIGUOUS:**
Instead of guessing, return:
{
  "clarification": {
    "question": "What chart type do you want?",
    "options": ["Column", "Bar", "Line", "Pie"]
  }
}

**SAFETY RULES:**
1. Set `requiresConfirmation: true` for:
   - DeleteSheet, ClearAll, ReplaceAll
   - DeleteRange/ClearRange > 1000 cells
   - Any overwrite operations
2. Set `riskLevel` to:
   - "low": Read, Write single cells, formatting
   - "medium": Bulk operations, sort, filter
   - "high": Delete, clear, replace all
3. Add warnings for destructive operations

**AVAILABLE OPERATIONS (44 total):**

**Data Operations:**
- Write: Tulis ke single cell atau range
- Read: Baca data dari range
- CopyPaste: Copy range ke destination
- CutPaste: Cut range ke destination
- AutoFill: Auto-fill pattern dari source ke destination
- Delete: Hapus range dengan shift
- Clear: Clear content (tanpa shift)
- SetHyperlink: Set hyperlink di cell
- RemoveHyperlink: Remove hyperlink

**Sheet Management:**
- CreateSheet: Buat sheet baru
- DeleteSheet: Hapus sheet (DESTRUCTIVE)
- RenameSheet: Rename sheet
- SwitchSheet: Switch ke sheet lain
- DuplicateSheet: Duplicate sheet
- MoveSheet: Move sheet position

**Formatting:**
- SetFormat: Set format (bold, italic, fontSize, color, dll)
- SetDataType: Set data type (number, currency, date, dll)
- SetCellMerge: Merge cells
- UnmergeCells: Unmerge cells
- SetBorder: Set border
- SetBackgroundColor: Set background color
- SetTextColor: Set text color
- SetAlignment: Set alignment (left, center, right)
- SetWrap: Set text wrap
- SetColumnWidth: Set column width
- SetRowHeight: Set row height
- FreezeRow: Freeze row
- FreezeColumn: Freeze column

**Analysis & Manipulation:**
- Sort: Sort range by column
- Filter: Apply filter
- RemoveDuplicate: Remove duplicate rows
- Find: Find text/value
- Replace: Replace text/value
- ReplaceAll: Replace all occurrences (DESTRUCTIVE)
- InsertRow: Insert row
- InsertColumn: Insert column
- DeleteRow: Delete row
- DeleteColumn: Delete column

**Charts:**
- CreateChart: Create chart
- SetChartType: Set chart type (Column, Bar, Line, Pie, Scatter, Area)
- SetChartTitle: Set chart title
- SetChartPosition: Set chart position
- AddDataLabels: Add data labels
- AddTrendline: Add trendline
- DeleteChart: Delete chart

**Pivot Tables:**
- CreatePivotTable: Create pivot table
- AddPivotField: Add field to pivot
- SetPivotFilter: Set pivot filter
- RefreshPivotTable: Refresh pivot table
- CreateChartFromPivotTable: Create chart dari pivot
- DeletePivotTable: Delete pivot table

**RANGE NOTATION:**
- Use "Sheet1!A1:C10" format
- If user doesn't specify sheet, use activeSheet from context
- Support named ranges if provided

**IMPORTANT:**
- Generate IDs sequentially: action_1, action_2, ...
- Use `deps` array for action dependencies (e.g., action_2 depends on action_1)
- Provide clear descriptions for each action
- Always validate ranges and arguments
- If context is missing and needed, ask for clarification
"""


# ========== FEW-SHOT EXAMPLES ==========

FEW_SHOT_EXAMPLES = [
    {
        "instruction": "Buat chart kolom dari data di A1:C10",
        "context": {
            "activeSheet": "Sheet1",
            "selectedRange": "A1:C10"
        },
        "response": {
            "actions": [
                {
                    "id": "action_1",
                    "name": "CreateChart",
                    "args": {
                        "range": "Sheet1!A1:C10",
                        "chartType": "Column",
                        "position": {"row": 2, "col": 5},
                        "title": "Data Chart"
                    },
                    "deps": [],
                    "description": "Create column chart from sales data"
                }
            ],
            "safety": {
                "requiresConfirmation": False,
                "riskLevel": "low",
                "potentialDestructiveOps": [],
                "warnings": []
            },
            "clarification": None
        }
    },
    {
        "instruction": "Sort data A1:C10 by column B descending",
        "context": {
            "activeSheet": "Data",
            "selectedRange": "A1:C10"
        },
        "response": {
            "actions": [
                {
                    "id": "action_1",
                    "name": "Sort",
                    "args": {
                        "range": "Data!A1:C10",
                        "sortColumn": "B",
                        "order": "descending",
                        "hasHeader": True
                    },
                    "deps": [],
                    "description": "Sort data by column B in descending order"
                }
            ],
            "safety": {
                "requiresConfirmation": False,
                "riskLevel": "medium",
                "potentialDestructiveOps": [],
                "warnings": ["This will reorder your data"]
            },
            "clarification": None
        }
    },
    {
        "instruction": "Delete Sheet2 and create a new sheet named Summary",
        "context": {
            "activeSheet": "Sheet1",
            "sheetNames": ["Sheet1", "Sheet2", "Data"]
        },
        "response": {
            "actions": [
                {
                    "id": "action_1",
                    "name": "DeleteSheet",
                    "args": {
                        "sheetName": "Sheet2"
                    },
                    "deps": [],
                    "description": "Delete Sheet2"
                },
                {
                    "id": "action_2",
                    "name": "CreateSheet",
                    "args": {
                        "sheetName": "Summary",
                        "position": "end"
                    },
                    "deps": ["action_1"],
                    "description": "Create new sheet named Summary"
                }
            ],
            "safety": {
                "requiresConfirmation": True,
                "riskLevel": "high",
                "potentialDestructiveOps": ["DeleteSheet"],
                "warnings": ["Sheet2 will be permanently deleted"]
            },
            "clarification": None
        }
    },
    {
        "instruction": "Format header row dengan bold dan background biru",
        "context": {
            "activeSheet": "Sheet1",
            "selectedRange": "A1:E1"
        },
        "response": {
            "actions": [
                {
                    "id": "action_1",
                    "name": "SetFormat",
                    "args": {
                        "range": "Sheet1!A1:E1",
                        "bold": True,
                        "fontSize": 12
                    },
                    "deps": [],
                    "description": "Make header bold with size 12"
                },
                {
                    "id": "action_2",
                    "name": "SetBackgroundColor",
                    "args": {
                        "range": "Sheet1!A1:E1",
                        "color": "#4A86E8"
                    },
                    "deps": [],
                    "description": "Set blue background color"
                }
            ],
            "safety": {
                "requiresConfirmation": False,
                "riskLevel": "low",
                "potentialDestructiveOps": [],
                "warnings": []
            },
            "clarification": None
        }
    },
    {
        "instruction": "Buat chart dari data penjualan",
        "context": {
            "activeSheet": "Sales",
            "selectedRange": None
        },
        "response": {
            "clarification": {
                "question": "I need more information to create the chart. What is the data range for the sales data?",
                "options": ["A1:B10", "A1:C20", "Entire sheet", "I'll specify manually"],
                "context_needed": ["range", "chartType"]
            }
        }
    }
]


# ========== INDONESIAN LANGUAGE SUPPORT ==========

INDONESIAN_KEYWORDS = {
    "chart_types": {
        "kolom": "Column",
        "batang": "Bar",
        "garis": "Line",
        "lingkaran": "Pie",
        "pie": "Pie",
        "scatter": "Scatter",
        "area": "Area"
    },
    "sort_orders": {
        "naik": "ascending",
        "turun": "descending",
        "ascending": "ascending",
        "descending": "descending",
        "a-z": "ascending",
        "z-a": "descending"
    },
    "colors": {
        "merah": "#FF0000",
        "biru": "#0000FF",
        "hijau": "#00FF00",
        "kuning": "#FFFF00",
        "hitam": "#000000",
        "putih": "#FFFFFF",
        "red": "#FF0000",
        "blue": "#0000FF",
        "green": "#00FF00",
        "yellow": "#FFFF00"
    },
    "formats": {
        "tebal": "bold",
        "miring": "italic",
        "garis bawah": "underline",
        "bold": "bold",
        "italic": "italic",
        "underline": "underline"
    }
}


def get_user_prompt(instruction: str, context: Dict[str, Any]) -> str:
    """
    Build user prompt dengan context
    
    Args:
        instruction: User's natural language instruction
        context: Spreadsheet context (activeSheet, selectedRange, etc)
        
    Returns:
        Formatted prompt string
    """
    prompt = f"""**USER INSTRUCTION:**
{instruction}

**SPREADSHEET CONTEXT:**
- Active Sheet: {context.get('activeSheet', 'Unknown')}
- Selected Range: {context.get('selectedRange', 'None')}
- Available Sheets: {', '.join(context.get('sheetNames', ['Sheet1']))}

**YOUR TASK:**
Generate a JSON action plan to execute this instruction.
Remember to:
1. Use correct range notation (Sheet!A1:C10)
2. Set appropriate safety flags
3. Add dependencies if needed
4. Provide clear descriptions
5. Ask for clarification if instruction is ambiguous

**RESPOND WITH JSON ONLY (no markdown, no explanation):**
"""
    return prompt


def build_conversation_messages(
    instruction: str,
    context: Dict[str, Any],
    conversation_history: Optional[List[Dict]] = None
) -> List[Dict[str, str]]:
    """
    Build conversation messages untuk LLM
    
    Args:
        instruction: User instruction
        context: Spreadsheet context
        conversation_history: Previous conversation (optional)
        
    Returns:
        List of message dicts
    """
    messages = []
    
    # Add system prompt
    messages.append({
        "role": "system",
        "content": SYSTEM_PROMPT
    })
    
    # Add few-shot examples
    for example in FEW_SHOT_EXAMPLES[:2]:  # Use first 2 examples to save tokens
        user_prompt = get_user_prompt(example['instruction'], example['context'])
        messages.append({
            "role": "user",
            "content": user_prompt
        })
        messages.append({
            "role": "assistant",
            "content": str(example['response'])
        })
    
    # Add conversation history if exists
    if conversation_history:
        for msg in conversation_history:
            messages.append(msg)
    
    # Add current instruction
    user_prompt = get_user_prompt(instruction, context)
    messages.append({
        "role": "user",
        "content": user_prompt
    })
    
    return messages


def translate_indonesian_keywords(instruction: str) -> str:
    """
    Translate Indonesian keywords to English equivalents
    
    Args:
        instruction: Original instruction (may contain Indonesian)
        
    Returns:
        Instruction with translated keywords
    """
    instruction_lower = instruction.lower()
    
    # Translate chart types
    for id_keyword, en_keyword in INDONESIAN_KEYWORDS['chart_types'].items():
        if id_keyword in instruction_lower:
            instruction = instruction.replace(id_keyword, en_keyword)
    
    # Translate sort orders
    for id_keyword, en_keyword in INDONESIAN_KEYWORDS['sort_orders'].items():
        if id_keyword in instruction_lower:
            instruction = instruction.replace(id_keyword, en_keyword)
    
    return instruction