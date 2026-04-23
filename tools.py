#!/usr/bin/env python3
"""
Conversational AI Agent - Tools and Functions

This module contains various tools and functions that the agent can use,
with a focus on lead capture functionality.

Requirements: Python 3.9+
"""

from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import json
import os
from pathlib import Path


def mock_lead_capture(name: str, email: str, platform: str) -> None:
    """
    Mock lead capture function that prints and logs lead information.
    
    This function:
    - Prints the lead capture confirmation
    - Logs the lead to leads.json file with timestamp
    
    Args:
        name (str): Lead's name
        email (str): Lead's email address
        platform (str): Platform where lead was captured
        
    Returns:
        None
    """
    # Print confirmation message
    print(f"Lead captured successfully: {name}, {email}, {platform}")
    
    # Create lead data structure
    lead_data = {
        "name": name,
        "email": email,
        "platform": platform,
        "captured_at": datetime.now().isoformat(),
        "status": "new"
    }
    
    # Log to JSON file
    log_lead_to_json(lead_data)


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
        # Check if file exists and load existing data
        if os.path.exists(leads_file):
            with open(leads_file, 'r', encoding='utf-8') as f:
                leads = json.load(f)
        else:
            leads = []
        
        # Add new lead
        leads.append(lead_data)
        
        # Save back to file
        with open(leads_file, 'w', encoding='utf-8') as f:
            json.dump(leads, f, indent=2, ensure_ascii=False)
        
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
        actions.append("Send welcome email with product information")
        actions.append("Schedule follow-up call within 24 hours")
        
        # Platform-specific actions
        platform = lead_data.get("platform", "").lower()
        if platform == "youtube":
            actions.append("Share YouTube-specific features and benefits")
        elif platform == "instagram":
            actions.append("Highlight video editing and social media features")
        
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
