from .tools import EXECUTE_SQL_TOOL, GET_SCHEMA_TOOL, dispatch_tool

class ChatAgent:
    def __init__(self, client, model, system_prompt):
        self.client = client
        self.model = model
        self.history = []
        self.system_prompt = system_prompt
        self.schema_cache = {}

    def _build_system(self) -> str:
        if not self.schema_cache:
            return self.system_prompt
        loaded = "\n".join(self.schema_cache.values())
        return self.system_prompt + f"\n\n## 已加载的数据库结构\n{loaded}"

    def chat(self, user_message: str) -> str:
        self.history.append({"role": "user", "content": user_message})

        while True:
            response = self.client.messages.create(
                model = self.model,
                max_tokens = 8000,
                temperature = 0.3,
                tools = [EXECUTE_SQL_TOOL, GET_SCHEMA_TOOL],
                messages = self.history,
                system = self._build_system()
            )

            if response.stop_reason == "end_turn":
                reply = response.content[0].text
                self.history.append({"role":"assistant", "content": reply})
                return reply

            if response.stop_reason == "tool_use":
                self.history.append({"role":"assistant", "content": response.content})

                for block in response.content:
                    if block.type == "tool_use":
                        tool_result = dispatch_tool(block.name, block.input)
                        if block.name == "get_schema":
                            self.schema_cache[block.input["database"]] = tool_result
                        self.history.append({"role":"user", "content": [{
                                                    "type": "tool_result",
                                                    "tool_use_id": block.id,
                                                    "content": tool_result
                                                }]
                                            })
                continue

    def chat_stream(self, user_message: str):
        self.history.append({"role": "user", "content": user_message})

        while True:
            with self.client.messages.stream(
                model = self.model,
                max_tokens = 8000,
                temperature = 0.3,
                tools = [EXECUTE_SQL_TOOL, GET_SCHEMA_TOOL],
                messages = self.history,
                system = self._build_system()
            ) as stream:
                reply = ""
                for text_chunk in stream.text_stream:
                    reply += text_chunk
                    yield text_chunk

                final_response = stream.get_final_message()

            if final_response.stop_reason == "end_turn":
                self.history.append({"role":"assistant", "content": reply})
                return

            if final_response.stop_reason == "tool_use":
                self.history.append({"role":"assistant", "content": final_response.content})

                for block in final_response.content:
                    if block.type == "tool_use":
                        tool_result = dispatch_tool(block.name, block.input)
                        if block.name == "get_schema":
                            self.schema_cache[block.input["database"]] = tool_result
                        self.history.append({"role":"user", "content": [{
                                                    "type": "tool_result",
                                                    "tool_use_id": block.id,
                                                    "content": tool_result
                                                }]
                                            })
                continue

    def get_display_history(self):
        display = []
        for msg in self.history:
            if isinstance(msg["content"], str):
                display.append({"role":msg["role"], "content":msg["content"]})
        return display
