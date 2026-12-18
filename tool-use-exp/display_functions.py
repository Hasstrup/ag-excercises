from IPython.display import display, HTML
import json

def pretty_print_chat_completion(response):
    def format_json(data):
        try:
            return json.dumps(data, indent=2)
        except:
            return str(data)
    steps_html = ""
    tool_sequence = []
    choice = response.choices[0]
    intermediate_messages = getattr(choice, "intermediate_messages", [])
    
    for step in intermediate_messages:
        if hasattr(step, "tool_calls") and step.tool_calls:
            for call in step.tool_calls:
                tool_name = call.function.name
                tool_sequence.append(tool_name)
                args = json.loads(call.function.arguments)
                steps_html += f"{tool_name}: {format_json(args)}"
        elif isinstance(step, dict) and step.get("role") == "tool":
            tool_name = step.get("name")
            tool_output = step.get("content")
            try:
                parsed_output = json.loads(tool_output)
            except:
                parsed_output += tool_output
                steps_html += f"{tool_name}: {format_json(args)}"
    final_message = choice.message.content
    steps_html += f"{final_message}"
    
    if tool_sequence:
        arrow_sequence = " -> ".join(tool_sequence)
        steps_html += f"{arrow_sequence}"
    display(HTML(steps_html))
            