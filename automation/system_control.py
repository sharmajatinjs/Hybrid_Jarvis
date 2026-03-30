import os
import pyautogui
import time
import shutil

def execute_system_task(action, target, payload):
    print(f"[SYSTEM] Executing OS Command: {action} on target: {target}")
    desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
    
    # 1. Lethal OS Commands (Power & Network)
    if action == "power_off":
        # Shuts down the PC in 10 seconds. 
        os.system("shutdown /s /t 10")
        return "System shutdown initiated."
        
    elif action == "wifi_off":
        # Disconnects from current Wi-Fi network
        os.system("netsh wlan disconnect")
        return "Wi-Fi disconnected."

    # 2. WhatsApp Hijack Protocol
    elif action == "whatsapp":
        person_name = target
        message = payload
        
        # Open WhatsApp Desktop App
        os.system("start whatsapp:")
        time.sleep(3) # Wait for app to load
        
        # Search for contact
        pyautogui.hotkey('ctrl', 'f')
        time.sleep(1)
        pyautogui.write(person_name)
        time.sleep(1.5) # Wait for search results
        pyautogui.press('enter')
        time.sleep(1)
        
        # Type message and send
        pyautogui.write(message)
        time.sleep(0.5)
        pyautogui.press('enter')
        
        return f"WhatsApp message sent to {person_name}."

    # 3. Dynamic Folders
    elif action == "create_folder":
        folder_name = target if target and target != "null" else "New_Workspace"
        folder_path = os.path.join(desktop_path, folder_name)
        os.makedirs(folder_path, exist_ok=True)
        return f"Created folder: {folder_name}"
        
    elif action == "delete_folder":
        folder_name = target if target and target != "null" else ""
        folder_path = os.path.join(desktop_path, folder_name)
        if os.path.exists(folder_path):
            shutil.rmtree(folder_path) 
            return f"Deleted folder: {folder_name}"
        return f"Folder {folder_name} not found."

    # 4. Standard Apps & Fallback
    elif action == "system":
        target_lower = str(target).lower() if target else payload.lower()
        if "edge" in target_lower or "browser" in target_lower:
            os.system("start msedge")
            return "Opened Edge."
        elif "notepad" in target_lower:
            os.system("start notepad")
            return "Opened Notepad."
        else:
            pyautogui.press('win')
            time.sleep(0.5)
            pyautogui.write(target if target != "null" else payload)
            time.sleep(0.5)
            pyautogui.press('enter')
            return f"Executed search for {target}"
            
    return "Action not recognized."