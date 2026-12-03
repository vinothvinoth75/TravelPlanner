
import asyncio
import inspect
import json

from groq import AsyncGroq


class Agent:

    def __init__(
        self,
        name: str,
        instructions: str,
        tools: list = None,
        max_steps: int = 5
    ):

        self.name = name
        self.instructions = instructions
        self.tools = tools or []
        self.max_steps = max_steps

        self.client = AsyncGroq()

    async def emit_event(self, event_callback, event):

        if event_callback:
            await event_callback(event)

    async def run(
        self,
        message: str,
        event_callback=None
    ):

        messages = [
            {
                "role": "system",
                "content": self.instructions
            },
            {
                "role": "user",
                "content": message
            }
        ]

        for step in range(1, self.max_steps + 1):

            print(f"[{self.name}] Step {step}")

            tool_schemas = [
                tool["definition"]
                for tool in self.tools
            ]

            response = await self.client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=messages,
                tools=tool_schemas if tool_schemas else None,
                tool_choice="auto" if tool_schemas else "none"
            )

            assistant_message = response.choices[0].message

            if not assistant_message.tool_calls:
                return assistant_message.content

            messages.append(
                assistant_message.model_dump(exclude_none=True)
            )

            async def execute_tool_call(tool_call):

                tool_name = tool_call.function.name

                arguments = json.loads(
                    tool_call.function.arguments
                )

                print(
                    f"[{self.name}] Calling tool: {tool_name}"
                )

                await self.emit_event(event_callback, {
                    "type": "tool_start",
                    "agent": self.name,
                    "tool": tool_name,
                    "message": f"{self.name} is calling {tool_name}..."
                })

                try:

                    result = await self.execute_tool(
                        tool_name,
                        arguments,
                        event_callback
                    )

                    await self.emit_event(event_callback, {
                        "type": "tool_complete",
                        "agent": self.name,
                        "tool": tool_name,
                        "message": f"{tool_name} completed successfully."
                    })

                    return {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(
                            result,
                            default=str
                        )
                    }

                except Exception as error:

                    await self.emit_event(event_callback, {
                        "type": "tool_error",
                        "agent": self.name,
                        "tool": tool_name,
                        "message": str(error)
                    })

                    raise

            tool_results = await asyncio.gather(
                *[
                    execute_tool_call(tool_call)
                    for tool_call in assistant_message.tool_calls
                ]
            )

            messages.extend(tool_results)

        raise RuntimeError(
            f"{self.name} exceeded MAX_STEPS={self.max_steps}"
        )

    async def execute_tool(
        self,
        tool_name: str,
        arguments: dict,
        event_callback=None
    ):

        for tool in self.tools:

            if tool["definition"]["function"]["name"] == tool_name:

                handler = tool["handler"]

                # Pass the callback only to handlers that support it.
                if "event_callback" in inspect.signature(handler).parameters:
                    result = handler(
                        **arguments,
                        event_callback=event_callback
                    )
                else:
                    result = handler(**arguments)

                if inspect.isawaitable(result):
                    result = await result

                return result

        raise ValueError(
            f"Unknown tool: {tool_name}"
        )


def agentAsTool(agent: Agent, description: str):

    async def handler(
        request: str,
        event_callback=None
    ):

        print(
            f"\n[Delegating] Supervisor -> {agent.name}"
        )

        result = await agent.run(
            request,
            event_callback=event_callback
        )

        print(
            f"[Completed] {agent.name}\n"
        )

        return result

    return {
        "definition": {
            "type": "function",
            "function": {
                "name": agent.name,
                "description": description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        "request": {
                            "type": "string",
                            "description": "The task assigned to this specialist agent"
                        }
                    },
                    "required": ["request"]
                }
            }
        },
        "handler": handler
    }
