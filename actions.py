import pyautogui
import time
from screenshot import ScreenshotManager


class ActionExecutor:
    def __init__(self, screenshot_manager: ScreenshotManager, config):
        self.screenshot_manager = screenshot_manager
        self.config = config
        pyautogui.FAILSAFE = True

    def execute(self, action):
        action_type = action.get("action", action.get("type", "")).lower()
        
        if action_type == "click":
            return self.click(action)
        elif action_type == "double_click":
            return self.double_click(action)
        elif action_type == "right_click":
            return self.right_click(action)
        elif action_type == "type":
            return self.type(action)
        elif action_type == "press":
            return self.press(action)
        elif action_type == "scroll":
            return self.scroll(action)
        elif action_type == "wait":
            return self.wait(action)
        elif action_type == "done":
            return self.done(action)
        else:
            raise ValueError(f"Unknown action type: {action_type}")

    def _get_coords(self, action):
        norm_x = action.get("x", 0.5)
        norm_y = action.get("y", 0.5)
        return self.screenshot_manager.denormalize_coords(norm_x, norm_y)

    def click(self, action):
        x, y = self._get_coords(action)
        pyautogui.click(x, y)
        return {"status": "success", "message": f"Clicked at ({x}, {y})"}

    def double_click(self, action):
        x, y = self._get_coords(action)
        pyautogui.doubleClick(x, y)
        return {"status": "success", "message": f"Double clicked at ({x}, {y})"}

    def right_click(self, action):
        x, y = self._get_coords(action)
        pyautogui.rightClick(x, y)
        return {"status": "success", "message": f"Right clicked at ({x}, {y})"}

    def type(self, action):
        text = action.get("text", "")
        pyautogui.write(text, interval=0.05)
        return {"status": "success", "message": f"Typed: {text}"}

    def press(self, action):
        key = action.get("key", "")
        presses = action.get("presses", 1)
        pyautogui.press(key, presses=presses)
        return {"status": "success", "message": f"Pressed: {key}"}

    def scroll(self, action):
        direction = action.get("direction", "down")
        amount = action.get("amount", 100)
        
        if direction.lower() == "up":
            pyautogui.scroll(amount)
        else:
            pyautogui.scroll(-amount)
        return {"status": "success", "message": f"Scrolled {direction} by {amount}"}

    def wait(self, action):
        seconds = action.get("seconds", 1.0)
        time.sleep(seconds)
        return {"status": "success", "message": f"Waited for {seconds} seconds"}

    def done(self, action):
        result = action.get("result", "Task completed")
        return {"status": "done", "message": result}
