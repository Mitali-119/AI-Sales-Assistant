#!/usr/bin/env python3
"""
Conversational AI Agent - Tools and Functions

This module contains various tools and functions that the agent can use,
with a focus on lead capture functionality.

Requirements: Python 3.9+
"""

from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from email.message import EmailMessage
import json
import os
import smtplib
import ssl
from pathlib import Path

from dotenv import load_dotenv


PROJECT_DIR = Path(__file__).resolve().parent
PARENT_DIR = PROJECT_DIR.parent

load_dotenv(PROJECT_DIR / ".env")
load_dotenv(PARENT_DIR / ".env")


def mock_lead_capture(name: str, email: str, platform: str) -> Dict[str, Any]:
    """
    Mock lead capture function that prints and logs lead information.
    
    This function:
    - Prints the lead capture confirmation
    - Logs the qualified service lead to leads.json file with timestamp
    
    Args:
        name (str): Lead's name
        email (str): Lead's email address
        platform (str): Service or solution interest
        
    Returns:
        Dict[str, Any]: Lead data with email delivery status
    """
    # Print confirmation message
    print(f"Lead captured successfully: {name}, {email}, {platform}")
    
    email_result = send_service_details_email(name, email, platform)

    # Create lead data structure
    lead_data = {
        "name": name,
        "email": email,
        "platform": platform,
        "captured_at": datetime.now().isoformat(),
        "status": "new",
        "email_delivery": email_result,
    }
    
    # Log to JSON file
    log_lead_to_json(lead_data)
    return lead_data


def send_service_details_email(name: str, email: str, platform: str) -> Dict[str, Any]:
    """
    Send service details to a captured lead using SMTP.

    If SMTP is not configured, the email is saved to email_outbox.json so the
    workflow remains demonstrable during local development and hackathon demos.
    """
    # Reload on every send so web_api.py picks up .env edits without stale values.
    load_dotenv(PROJECT_DIR / ".env", override=True)
    load_dotenv(PARENT_DIR / ".env", override=True)

    subject = f"Your AI Sales Assistant inquiry: {platform}"
    plain_body = build_service_email_text(name, platform)
    html_body = build_service_email_html(name, platform)

    smtp_host = os.getenv("SMTP_HOST", "").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_username = os.getenv("SMTP_USERNAME", "").strip()
    smtp_password = os.getenv("SMTP_PASSWORD", "").strip()
    smtp_from_email = os.getenv("SMTP_FROM_EMAIL", smtp_username).strip()
    smtp_from_name = os.getenv("SMTP_FROM_NAME", "AI Sales Assistant").strip()

    missing_config = not all([smtp_host, smtp_username, smtp_password, smtp_from_email])
    if missing_config:
        outbox_entry = {
            "to": email,
            "subject": subject,
            "plain_body": plain_body,
            "html_body": html_body,
            "created_at": datetime.now().isoformat(),
            "status": "queued_no_smtp_config",
        }
        append_json_record("email_outbox.json", outbox_entry)
        print("SMTP is not configured. Email saved to email_outbox.json")
        return {
            "sent": False,
            "status": "queued_no_smtp_config",
            "message": "SMTP not configured; email saved to local outbox.",
        }

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = f"{smtp_from_name} <{smtp_from_email}>"
    message["To"] = email
    message.set_content(plain_body)
    message.add_alternative(html_body, subtype="html")

    try:
        context = ssl.create_default_context()
        with smtplib.SMTP(smtp_host, smtp_port, timeout=20) as server:
            server.starttls(context=context)
            server.login(smtp_username, smtp_password)
            server.send_message(message)

        return {
            "sent": True,
            "status": "sent",
            "message": "Service details email sent successfully.",
        }
    except Exception as exc:
        failed_entry = {
            "to": email,
            "subject": subject,
            "plain_body": plain_body,
            "html_body": html_body,
            "created_at": datetime.now().isoformat(),
            "status": "smtp_failed",
            "error": str(exc),
        }
        append_json_record("email_outbox.json", failed_entry)
        print(f"Email sending failed: {exc}")
        return {
            "sent": False,
            "status": "smtp_failed",
            "message": "Email sending failed; email saved to local outbox.",
            "error": str(exc),
        }


def build_service_email_text(name: str, platform: str) -> str:
    service_note = get_service_note(platform)
    return f"""Hi {name},

Thanks for your interest in {platform}.

Here are the next-step details:

1. We received your service interest and captured it as a qualified sales lead.
2. A good next step is a short discovery call to understand your goals, timeline, and scope.
3. Pricing depends on the exact requirements, integrations, and deployment needs.
4. For this service, the recommended discovery focus is:
   {service_note}

What to prepare before follow-up:
- Your business goal
- Required features or workflow
- Preferred timeline
- Any existing website, app, CRM, WhatsApp, or email tools you want to connect

Regards,
AI Sales Assistant
"""


def build_service_email_html(name: str, platform: str) -> str:
    service_note = get_service_note(platform)
    return f"""\
<html>
  <body style="font-family: Arial, sans-serif; color: #18202f; line-height: 1.6;">
    <h2>Thanks for your interest in {platform}</h2>
    <p>Hi {name},</p>
    <p>We received your service interest and captured it as a qualified sales lead.</p>
    <h3>Next steps</h3>
    <ul>
      <li>Schedule a short discovery discussion.</li>
      <li>Understand your business goal, timeline, and scope.</li>
      <li>Prepare a relevant service recommendation or quote.</li>
    </ul>
    <h3>Recommended discovery focus</h3>
    <p>{service_note}</p>
    <h3>What to prepare</h3>
    <ul>
      <li>Your business goal</li>
      <li>Required features or workflow</li>
      <li>Preferred timeline</li>
      <li>Existing website, app, CRM, WhatsApp, or email tools to connect</li>
    </ul>
    <p>Regards,<br />AI Sales Assistant</p>
  </body>
</html>
"""


def get_service_note(platform: str) -> str:
    service = platform.lower()
    if "website" in service or "web" in service:
        return "Clarify pages, branding, content, lead forms, hosting, and launch timeline."
    if "mobile" in service or "app" in service:
        return "Clarify target users, app features, login needs, notifications, and platform support."
    if "hosting" in service or "cloud" in service:
        return "Clarify traffic needs, deployment stack, uptime expectations, and maintenance support."
    if "enterprise" in service or "software" in service:
        return "Clarify internal workflow, user roles, dashboards, reports, and integrations."
    if "bot" in service or "automation" in service:
        return "Clarify conversation goals, lead fields, integrations, escalation rules, and analytics."
    return "Clarify goals, required features, target users, timeline, and success criteria."


def append_json_record(path: str, record: Dict[str, Any]) -> None:
    try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                records = json.load(f)
        else:
            records = []

        records.append(record)

        with open(path, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2, ensure_ascii=False)
    except Exception as exc:
        print(f"Error writing {path}: {exc}")


def log_lead_to_json(lead_data: Dict[str, Any]) -> None:
    """
    Log lead data to leads.json file.
    
    Args:
        lead_data (Dict[str, Any]): Lead information to log
        
    Returns:
        None
    """
    leads_file = "leads.json"

    try:
        append_json_record(leads_file, lead_data)
        print(f"Lead logged to {leads_file}")
        
    except Exception as e:
        print(f"Error logging lead to JSON: {e}")


class LeadCaptureTool:
    """
    Tool for capturing and managing leads from user conversations.
    
    This class is responsible for:
    - Extracting lead information from conversations
    - Validating lead data
    - Storing lead information
    - Generating follow-up actions
    """
    
    def __init__(self, storage_path: str = "leads.json"):
        """
        Initialize the lead capture tool.
        
        Args:
            storage_path (str): Path to store lead data
            
        Returns:
            None
        """
        self.storage_path = storage_path
        self._ensure_storage_file()
    
    def _ensure_storage_file(self) -> None:
        """
        Ensure the storage file exists.
        
        Returns:
            None
        """
        if not os.path.exists(self.storage_path):
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump([], f)
    
    def extract_lead_info(self, user_message: str, entities: Dict[str, str]) -> Dict[str, Any]:
        """
        Extract lead information from user message and entities.
        
        Args:
            user_message (str): The user input message
            entities (Dict[str, str]): Extracted entities from intent classification
            
        Returns:
            Dict[str, Any]: Structured lead information
        """
        lead_info = {
            "name": entities.get("name", "Unknown"),
            "email": entities.get("email", ""),
            "platform": entities.get("platform", "unknown"),
            "phone": entities.get("phone", ""),
            "message": user_message,
            "captured_at": datetime.now().isoformat(),
            "status": "new"
        }
        
        return lead_info
    
    def validate_lead_data(self, lead_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate lead data for completeness and accuracy.
        
        Args:
            lead_data (Dict[str, Any]): The lead data to validate
            
        Returns:
            Tuple[bool, List[str]]: Validation result and list of missing fields
        """
        missing_fields = []
        
        # Check required fields
        if not lead_data.get("email"):
            missing_fields.append("email")
        
        if not lead_data.get("name") or lead_data.get("name") == "Unknown":
            missing_fields.append("name")
        
        # Basic email validation
        email = lead_data.get("email", "")
        if email and "@" not in email:
            missing_fields.append("valid_email")
        
        return len(missing_fields) == 0, missing_fields
    
    def save_lead(self, lead_data: Dict[str, Any]) -> bool:
        """
        Save lead information to storage.
        
        Args:
            lead_data (Dict[str, Any]): The lead data to save
            
        Returns:
            bool: True if successfully saved, False otherwise
        """
        try:
            # Load existing leads
            if os.path.exists(self.storage_path):
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    leads = json.load(f)
            else:
                leads = []
            
            # Add unique ID
            lead_data["id"] = f"lead_{len(leads) + 1}_{int(datetime.now().timestamp())}"
            
            # Add new lead
            leads.append(lead_data)
            
            # Save back to file
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(leads, f, indent=2, ensure_ascii=False)
            
            return True
            
        except Exception as e:
            print(f"Error saving lead: {e}")
            return False
    
    def generate_follow_up_actions(self, lead_data: Dict[str, Any]) -> List[str]:
        """
        Generate appropriate follow-up actions for the lead.
        
        Args:
            lead_data (Dict[str, Any]): The lead data
            
        Returns:
            List[str]: List of recommended follow-up actions
        """
        actions = []
        
        # Basic follow-up actions
        actions.append("Send welcome email with relevant service information")
        actions.append("Schedule follow-up call within 24 hours")
        
        # Service-specific actions
        platform = lead_data.get("platform", "").lower()
        if "website" in platform:
            actions.append("Share website development discovery checklist")
        elif "mobile" in platform or "app" in platform:
            actions.append("Share mobile app requirement questions")
        elif "hosting" in platform or "cloud" in platform:
            actions.append("Share hosting and deployment requirement questions")
        elif "bot" in platform or "automation" in platform:
            actions.append("Share AI bot and automation workflow options")
        
        return actions
    
    def get_lead_summary(self, lead_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a summary of a specific lead.
        
        Args:
            lead_id (str): The unique identifier for the lead
            
        Returns:
            Optional[Dict[str, Any]]: Lead summary or None if not found
        """
        try:
            if os.path.exists(self.storage_path):
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    leads = json.load(f)
                
                for lead in leads:
                    if lead.get("id") == lead_id:
                        return lead
            
            return None
            
        except Exception as e:
            print(f"Error retrieving lead: {e}")
            return None


class ToolManager:
    """
    Manager class for all available tools.
    
    This class coordinates access to various tools and functions
    that the agent can utilize during conversations.
    """
    
    def __init__(self):
        """
        Initialize the tool manager.
        
        Returns:
            None
        """
        self.lead_capture_tool = LeadCaptureTool()
        self.available_tools = {
            "lead_capture": self.lead_capture_tool,
            "mock_lead_capture": mock_lead_capture
        }
    
    def get_available_tools(self) -> List[str]:
        """
        Get list of available tools.
        
        Returns:
            List[str]: List of available tool names
        """
        return list(self.available_tools.keys())
    
    def execute_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Any:
        """
        Execute a specific tool with given parameters.
        
        Args:
            tool_name (str): Name of the tool to execute
            parameters (Dict[str, Any]): Parameters for the tool
            
        Returns:
            Any: Result of tool execution
        """
        if tool_name not in self.available_tools:
            raise ValueError(f"Tool '{tool_name}' not available")
        
        tool = self.available_tools[tool_name]
        
        if tool_name == "mock_lead_capture":
            return tool(
                parameters.get("name", ""),
                parameters.get("email", ""),
                parameters.get("platform", "")
            )
        else:
            # For other tools, try to call appropriate method
            method_name = parameters.get("method", "")
            if hasattr(tool, method_name):
                method = getattr(tool, method_name)
                return method(**{k: v for k, v in parameters.items() if k != "method"})
            else:
                raise ValueError(f"Method '{method_name}' not found on tool '{tool_name}'")


# Global instance for reuse
_global_tool_manager = None

def get_tool_manager() -> ToolManager:
    """
    Get a global instance of the tool manager.
    
    Returns:
        ToolManager: Global tool manager instance
    """
    global _global_tool_manager
    if _global_tool_manager is None:
        _global_tool_manager = ToolManager()
    return _global_tool_manager
