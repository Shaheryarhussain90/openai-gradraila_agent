from connection import config
from pydantic import BaseModel
import asyncio
import rich
from agents import(Agent, Runner, input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered
)

class parentoutput (BaseModel):
    response : str
    isweightexced:  bool

parent_agents = Agent(name="parent_agent",
                      instructions="You are a parent agent, you task is if child increase above 27 Degree gracefullly AC stop them",
                      output_type= parentoutput)
@input_guardrail
async def parent_gradrails(ctx, agent, input):
    result = await Runner.run(parent_agents, input, run_config=config)
    rich.print(result)
    return GuardrailFunctionOutput(
         output_info =result.final_output.response,
         tripwire_triggered=result.final_output.isweightexced
    )

child_agent = Agent(name= "child agent",
                    instructions="you are child agent",
                    input_guardrails=[parent_gradrails]
)
   
async def main():
    try:
        result = await Runner.run(child_agent,
                                  "child room AC temperature is 20", run_config=config)
        print("dear child turn off AC")
    except InputGuardrailTripwireTriggered:
        print("Son open the AC")

if __name__=="__main__":
    asyncio.run(main())
