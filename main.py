from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import re
import json

app = FastAPI()

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def parse_query(q: str) -> dict:
    """
    Parse the query string and return the function name and arguments.
    """
    q_lower = q.lower()
    
    # Pattern 1: Ticket Status - "What is the status of ticket <id>?"
    if "ticket" in q_lower and "status" in q_lower:
        match = re.search(r'ticket\s+(\d+)', q_lower)
        if match:
            ticket_id = int(match.group(1))
            return {
                "name": "get_ticket_status",
                "arguments": json.dumps({"ticket_id": ticket_id})
            }
    
    # Pattern 2: Schedule Meeting - "Schedule a meeting on <date> at <time> in <room>."
    if "schedule" in q_lower and "meeting" in q_lower:
        date_match = re.search(r'(\d{4}-\d{2}-\d{2})', q)
        time_match = re.search(r'(\d{2}:\d{2})', q)
        room_match = re.search(r'in\s+([^.]+?)(?:\.|$)', q, re.IGNORECASE)
        
        if date_match and time_match and room_match:
            date = date_match.group(1)
            time = time_match.group(1)
            meeting_room = room_match.group(1).strip()
            
            return {
                "name": "schedule_meeting",
                "arguments": json.dumps({
                    "date": date,
                    "time": time,
                    "meeting_room": meeting_room
                })
            }
    
    # Pattern 3: Expense Balance - "Show my expense balance for employee <id>."
    if "expense" in q_lower and "balance" in q_lower:
        match = re.search(r'employee\s+(\d+)', q_lower)
        if match:
            employee_id = int(match.group(1))
            return {
                "name": "get_expense_balance",
                "arguments": json.dumps({"employee_id": employee_id})
            }
    
    # Pattern 4: Performance Bonus - "Calculate performance bonus for employee <id> for <year>."
    if "performance" in q_lower and "bonus" in q_lower:
        employee_match = re.search(r'employee\s+(\d+)', q_lower)
        year_match = re.search(r'for\s+(\d{4})', q_lower)
        
        if employee_match and year_match:
            employee_id = int(employee_match.group(1))
            current_year = int(year_match.group(1))
            
            return {
                "name": "calculate_performance_bonus",
                "arguments": json.dumps({
                    "employee_id": employee_id,
                    "current_year": current_year
                })
            }
    
    # Pattern 5: Office Issue Reporting - "Report office issue <code> for the <department> department."
    if "office" in q_lower and "issue" in q_lower and "report" in q_lower:
        code_match = re.search(r'issue\s+(\d+)', q_lower)
        dept_match = re.search(r'for\s+the\s+(\w+)\s+department', q, re.IGNORECASE)
        
        if code_match and dept_match:
            issue_code = int(code_match.group(1))
            department = dept_match.group(1)
            
            return {
                "name": "report_office_issue",
                "arguments": json.dumps({
                    "issue_code": issue_code,
                    "department": department
                })
            }
    
    # If no pattern matches
    return {
        "name": "unknown",
        "arguments": json.dumps({"error": "Could not parse query"})
    }


@app.get("/execute")
async def execute(q: str):
    """
    Execute the appropriate function based on the query parameter.
    """
    result = parse_query(q)
    return JSONResponse(content=result)