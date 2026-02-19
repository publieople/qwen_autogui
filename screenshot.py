import mss
import mss.tools
import base64
from PIL import Image
import io


class ScreenshotManager:
    def __init__(self, config):
        self.config = config
        self.sct = mss.mss()
        self.monitor = self.sct.monitors[0]
        self.original_width = self.monitor["width"]
        self.original_height = self.monitor["height"]
        self.send_width = config.get("screen", {}).get("send_width", 1024)
        self.send_height = config.get("screen", {}).get("send_height", 1024)

    def get_screen_size(self):
        return {
            "width": self.original_width,
            "height": self.original_height
        }

    def take_screenshot(self):
        screenshot = self.sct.grab(self.monitor)
        img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
        return img

    def get_screenshot_base64(self):
        img = self.take_screenshot()
        resized = img.resize((self.send_width, self.send_height), Image.Resampling.LANCZOS)
        
        buffer = io.BytesIO()
        format = self.config.get("screen", {}).get("format", "jpeg")
        quality = self.config.get("screen", {}).get("quality", 90)
        
        if format.lower() == "png":
            resized.save(buffer, format="PNG")
        else:
            resized.save(buffer, format="JPEG", quality=quality, optimize=True)
        
        return base64.b64encode(buffer.getvalue()).decode("utf-8")

    def normalize_coords(self, x, y):
        return x / self.original_width, y / self.original_height

    def denormalize_coords(self, norm_x, norm_y):
        actual_x = int(norm_x * self.original_width)
        actual_y = int(norm_y * self.original_height)
        return actual_x, actual_y

    def close(self):
        self.sct.close()
