from connection import config
from pydantic import BaseModel
import asyncio
import rich
from agents import(Agent, Runner, input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered )

class teacheroutput(BaseModel):
    response : str
    isweightexced : bool

teacher_agent = Agent(
    name="Teacher agent",
    instructions="you are a teacher agent, your task is to when student ask question teacher quickly answer",
    #   instructions="""you are a teacher agent,
    #      your task is if a student says sir please change my slot day and time
    #     and  if teacher slove the student query then it is ok, but if no then ask the  student ask  talk to the admin  """,
        output_type=teacheroutput
        )
@input_guardrail
async def teacher_gradrail(ctx, agent, input):
    result = await Runner.run(
        teacher_agent,
        input, run_config=config)
    rich.print(result)
    return GuardrailFunctionOutput(
    output_info = result.final_output.response,
    tripwire_triggered= result.final_output.isweightexced
    )
student_agent = Agent(
    name = "Student agent",
    instructions="you are a Student agent",
    input_guardrails = [teacher_gradrail],

)
async def main():
    try : 
        result = await Runner.run(
            student_agent,
            "student sir please change my slot day and time",
            run_config=config
        )
        print("i cant change your slot day and time please talk to admin")

    except InputGuardrailTripwireTriggered:
        print(" ")

if __name__=="__main__":
    asyncio.run(main())


