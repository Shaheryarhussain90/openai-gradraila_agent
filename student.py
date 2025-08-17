from connection import config
import asyncio
from datetime import datetime
import rich
from pydantic import BaseModel
from agents import (Agent, Runner, input_guardrail, OutputGuardrailTripwireTriggered, GuardrailFunctionOutput, function_tool)


@function_tool
def date_time():
    _now = datetime.now()
    # Fix the typo in strftime method and correct format string
    return _now.strftime("The current date and time is %d-%m-%y %H:%M:%S")


class StudentClass(BaseModel):
    response: str
    isweight: bool


student_agent = Agent(
    name="student agent",
    instructions="You are a student agent. If the student is a GIAIC student, gracefully welcome them; otherwise, stop them.",
    output_type=StudentClass
)


@input_guardrail
async def securityGuard(ctx, agent, input):
    result = await Runner.run(student_agent, input, run_config=config)
    rich.print(result.final_output)
    return GuardrailFunctionOutput(
        output_info=result.final_output.response,
        tripwire_triggered=result.final_output.isweight
    )


Guard_agent = Agent(
    name="Guard agent",
    instructions="You are a guard agent.",
    input_guardrails=[securityGuard],
    tools=[date_time]
)


async def main():
    try:
        result = await Runner.run(
            Guard_agent,
            "I'm a PIAIC student",
            run_config=config
        )
        # If tripwire not triggered, welcome the student
        print("You are a GIAIC student, welcome to the governor house")
    except OutputGuardrailTripwireTriggered:
        print("You cannot come inside the Governor house")


if __name__ == "__main__":
    asyncio.run(main())
