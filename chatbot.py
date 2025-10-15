#!/usr/bin/env python3
import re

# FAKE DATA - THIS IS NOT A REAL DATABASE
# In a real application, you would be using a real database
users = {
    "user_1234": {
        "name": "John Doe",
        "email": "john.doe@email.com",
        "past_orders": [
            "order_5678",
            "order_ABCD"
        ]
    }
}

orders = {
    "order_5678": {
        "amount": 25.50,
        "date": "2024-01-15",
        "status": "shipped"
    },
    "order_ABCD": {
        "amount": 78.99,
        "date": "2024-02-28",
        "status": "processing"
    }
}


def get_user(user_id: str) -> dict:
    """
    Looks up a user by their user ID

    Args:
        user_id (str): The user's unique ID

    Returns:
        dict: The user's data
    """
    print(f"Looking up user: {user_id}")
    return users.get(user_id)


def get_order(order_id: str) -> dict:
    """
    Looks up an order by its order ID

    Args:
        order_id (str): The order's unique ID

    Returns:
        dict: The order's data
    """
    print(f"Looking up order: {order_id}")
    return orders.get(order_id)


def cancel_order(order_id: str) -> bool:
    """
    Cancels an order by its order ID

    Args:
        order_id (str): The order's unique ID

    Returns:
        bool: True if the order was successfully cancelled, False otherwise
    """
    print(f"Canceling order: {order_id}")
    if order_id in orders:
        # In a real application, you would have more complex logic here
        # to check if an order can be cancelled
        orders[order_id]["status"] = "cancelled"
        return True
    return False


def process_tool_call(tool_name, tool_input):
    if tool_name == "get_user":
        return get_user(tool_input["user_id"])
    elif tool_name == "get_order":
        return get_order(tool_input["order_id"])
    elif tool_name == "cancel_order":
        return cancel_order(tool_input["order_id"])

def extract_reply(text):
    pattern = r'<reply>(.*?)</reply>'
    match = re.search(pattern, text, re.DOTALL)
    if match:
        return match.group(1)
    else:
        return None    

def simple_chat():
    system_prompt = """
    You are a customer support chat bot for an online retailer
    called Acme Co.Your job is to help users look up their account, 
    orders, and cancel orders.Be helpful and brief in your responses.
    You have access to a set of tools, but only use them when needed.  
    If you do not have enough information to use a tool correctly, 
    ask a user follow up questions to get the required inputs.
    Do not call any of the tools unless you have the required 
    data from a user. 

    In each conversational turn, you will begin by thinking about 
    your response. Once you're done, you will write a user-facing 
    response. It's important to place all user-facing conversational 
    responses in <reply></reply> XML tags to make them easy to parse.
    """
    user_message = input("\nUser: ")
    messages = [{"role": "user", "content": user_message}]
    while True:
        if user_message == "quit":
            break
        #If the last message is from the assistant, 
        # get another input from the user
        if messages[-1].get("role") == "assistant":
            user_message = input("\nUser: ")
            messages.append({"role": "user", "content": user_message})

        #Send a request to Claude
        response = client.messages.create(
            model=MODEL_NAME,
            system=system_prompt,
            max_tokens=4096,
            tools=tools,
            messages=messages
        )
        # Update messages to include Claude's response
        messages.append(
            {"role": "assistant", "content": response.content}
        )

        #If Claude stops because it wants to use a tool:
        if response.stop_reason == "tool_use":
            #Naive approach assumes only 1 tool is called at a time
            tool_use = response.content[-1] 
            tool_name = tool_use.name
            tool_input = tool_use.input
            print(f"=====Claude wants to use the {tool_name} tool=====")


            #Actually run the underlying tool functionality on our db
            tool_result = process_tool_call(tool_name, tool_input)

            #Add our tool_result message:
            messages.append(
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": tool_use.id,
                            "content": str(tool_result),
                        }
                    ],
                },
            )
        else: 
            #If Claude does NOT want to use a tool, 
            #just print out the text reponse
            model_reply = extract_reply(response.content[0].text)
            print("\nAcme Co Support: " + f"{model_reply}" )

if __name__ == '__main__':
    simple_chat()
