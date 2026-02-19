import json
import time
from openai import OpenAI
from screenshot import ScreenshotManager
from actions import ActionExecutor


class Agent:
    def __init__(self, config):
        self.config = config
        llm_config = config.get("llm", {})
        
        self.client = OpenAI(
            base_url=llm_config.get("base_url"),
            api_key=llm_config.get("api_key")
        )
        self.model = llm_config.get("model", "gpt-4o")
        self.max_tokens = llm_config.get("max_tokens", 4096)
        self.temperature = llm_config.get("temperature", 0.7)
        
        self.screenshot_manager = ScreenshotManager(config)
        self.action_executor = ActionExecutor(self.screenshot_manager, config)
        
        self.agent_config = config.get("agent", {})
        self.max_iterations = self.agent_config.get("max_iterations", 50)
        self.wait_after_action = self.agent_config.get("wait_after_action", 1.0)
        self.verbose = self.agent_config.get("verbose", True)
        
        self.system_prompt = self.agent_config.get("system_prompt", "")

    def _log(self, message):
        if self.verbose:
            print(message)

    def _build_messages(self, task, iteration, action_history):
        messages = [
            {
                "role": "system",
                "content": self.system_prompt
            }
        ]
        
        history_text = ""
        if action_history:
            history_text = "\n之前的操作历史:\n"
            for i, (action, result) in enumerate(action_history[-5:], 1):
                history_text += f"{i}. {action} -> {result}\n"
        
        user_content = f"""当前任务：{task}
当前是第 {iteration + 1} 次循环 (最多 {self.max_iterations} 次){history_text}

请分析当前屏幕截图，然后返回下一步操作。
返回 JSON 格式，例如：
{{"action": "click", "x": 0.5, "y": 0.5}}
{{"action": "type", "text": "hello"}}
{{"action": "press", "key": "enter"}}
{{"action": "done", "result": "任务已完成"}}"""

        base64_image = self.screenshot_manager.get_screenshot_base64()
        
        messages.append({
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": user_content
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{base64_image}"
                    }
                }
            ]
        })
        
        return messages

    def _parse_response(self, response_content):
        content = response_content.strip()
        
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        
        content = content.strip()
        
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            self._log(f"JSON 解析失败，尝试提取 JSON: {content[:100]}")
            
            start = content.find("{")
            end = content.rfind("}") + 1
            if start != -1 and end > start:
                json_str = content[start:end]
                return json.loads(json_str)
            
            raise ValueError(f"无法解析 AI 响应：{content}")

    def run(self, task):
        self._log(f"开始执行任务：{task}")
        self._log(f"屏幕分辨率：{self.screenshot_manager.get_screen_size()}")
        
        action_history = []
        
        for iteration in range(self.max_iterations):
            self._log(f"\n{'='*50}")
            self._log(f"迭代 {iteration + 1}/{self.max_iterations}")
            
            try:
                messages = self._build_messages(task, iteration, action_history)
                
                self._log("正在截图并发送给 AI...")
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature
                )
                
                content = response.choices[0].message.content
                self._log(f"AI 响应：{content[:200]}...")
                
                action = self._parse_response(content)
                self._log(f"解析后的操作：{action}")
                
                result = self.action_executor.execute(action)
                self._log(f"执行结果：{result}")
                
                action_history.append((str(action), result.get("message", "")))
                
                if result.get("status") == "done":
                    self._log(f"\n任务完成！结果：{result.get('message')}")
                    return {
                        "success": True,
                        "result": result.get("message"),
                        "iterations": iteration + 1,
                        "history": action_history
                    }
                
                time.sleep(self.wait_after_action)
                
            except Exception as e:
                self._log(f"错误：{e}")
                action_history.append(("ERROR", str(e)))
                
                if "max_iterations" in str(e).lower() or "token" in str(e).lower():
                    break
        
        self._log("\n达到最大迭代次数，任务未完成")
        return {
            "success": False,
            "result": "达到最大迭代次数",
            "iterations": self.max_iterations,
            "history": action_history
        }

    def close(self):
        self.screenshot_manager.close()
