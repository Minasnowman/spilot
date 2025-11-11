# 🧠 Google Gemini Integration in AG2

---

## ⚙️ Installation

To install **AG2** with Gemini features, simply run:

```bash
pip install ag2[gemini]
```

### Additional Dependencies

In this notebook, we’ll explore how to use **Gemini** in AG2 alongside other tools.
Install the necessary dependencies using:

```bash
pip install ag2[gemini,retrievechat,lmm]
```

> **💡 Tip**
> If you already have `autogen` or `ag2` installed, just upgrade:
>
> ```bash
> pip install -U autogen[gemini,retrievechat,lmm]
> ```
>
> or
>
> ```bash
> pip install -U ag2[gemini,retrievechat,lmm]
> ```
>
> Both **autogen** and **ag2** are aliases for the same PyPI package.

---

## 🌟 Features

AG2 handles all backend LLM integrations — there’s no need to manage OpenAI or Google GenAI SDKs separately.
You can create different agents with various LLM backends using `AssistantAgent`.

Supported Gemini features include:

* ✅ Function & Tool Calling
* ✅ Structured Outputs ([Notebook Example](#))
* ✅ Accurate Token Usage & Cost tracking (based on Google’s API pricing, Dec 2024)

> Think of AG2 as your “universal adapter” — it handles all the messy authentication and setup so you can focus on logic and flow.

---

## 🔍 Main Distinctions

| **Feature**             | **Description**                                                                             |
| ----------------------- | ------------------------------------------------------------------------------------------- |
| **System Instructions** | Gemini supports system-level behavior control through a `system_instruction` field.         |
| **Authentication**      | If no API key is set, AG2 authenticates automatically via Google Cloud’s default auth flow. |
| **Service Accounts**    | Supported — provide your JSON key file for direct service-level access.                     |

### Example `OAI_CONFIG_LIST`

```json
[
    {
        "model": "gemini-2.0-flash-lite",
        "api_key": "your Google's GenAI Key goes here",
        "api_type": "google"
    },
    {
        "model": "gemini-2.0-flash",
        "api_type": "google"
    },
    {
        "model": "gemini-1.5-pro",
        "project_id": "your-awesome-google-cloud-project-id",
        "location": "us-west1",
        "google_application_credentials": "your-google-service-account-key.json",
        "api_type": "google"
    }
]
```

> **💡 Tip**
> You can also store your Gemini API key as an environment variable:
>
> ```bash
> export GOOGLE_GEMINI_API_KEY="your_api_key"
> ```
>
> For more info, check the **LLMs documentation** on environment variables.

---

## 💻 Gemini Coding Example

Below is a simple example showing how to use Gemini with AG2 for code generation and execution.

```python
import autogen
from autogen import AssistantAgent, UserProxyAgent, LLMConfig
from autogen.code_utils import content_str

seed = 42  # for caching; use None for no caching
llm_config_gemini = LLMConfig.from_json(
    path="OAI_CONFIG_LIST",
    seed=seed,
).where(model="gemini-2.0-flash-lite")

assistant = AssistantAgent(
    name="assistant",
    system_message=(
        "You are a helpful coding assistant. "
        "After your code has been executed and you have a code execution result, say 'ALL DONE'. "
        "Do not say 'ALL DONE' in the same response as code."
    ),
    max_consecutive_auto_reply=3,
    llm_config=llm_config_gemini,
)

user_proxy = UserProxyAgent(
    "user_proxy",
    code_execution_config={"work_dir": "coding", "use_docker": False},
    human_input_mode="NEVER",
    is_termination_msg=lambda x: content_str(x.get("content")).find("ALL DONE") >= 0,
)

result = user_proxy.initiate_chat(
  recipient=assistant,
  message="Sort the array with Bubble Sort: [4, 1, 5, 2, 3]"
)
```

---

### 🧩 Example Output

```
user_proxy (to assistant):

Sort the array with Bubble Sort: [4, 1, 5, 2, 3]

--------------------------------------------------------------------------------
/app/ag2/autogen/oai/gemini.py:880: UserWarning: Cost calculation is not implemented for model gemini-2.0-flash-lite. Cost will be calculated zero.
  warnings.warn(
assistant (to user_proxy):

'''python
def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]

arr = [4, 1, 5, 2, 3]
bubble_sort(arr)
print(arr)
'''

--------------------------------------------------------------------------------

>>>>>>>> EXECUTING CODE BLOCK 0 (inferred language is python)...
user_proxy (to assistant):

exitcode: 0 (execution succeeded)
Code output:
[1, 2, 3, 4, 5]

--------------------------------------------------------------------------------
assistant (to user_proxy):

ALL DONE
```

---

## 🖼️ Gemini Vision Example

Gemini’s models also support **multimodal inputs**, meaning they can process **text + images**.
Let’s create a **multimodal agent** to analyze an image.

```python
import autogen
from autogen import UserProxyAgent, LLMConfig
from autogen.agentchat.contrib.multimodal_conversable_agent import MultimodalConversableAgent

seed = None  # for caching
llm_config_gemini_vision = LLMConfig.from_json(
    path="OAI_CONFIG_LIST",
    seed=seed,
).where(model="gemini-2.0-flash")

image_agent = MultimodalConversableAgent(
    "Gemini Vision",
    max_consecutive_auto_reply=1,
    llm_config=llm_config_gemini_vision,
)

user_proxy = UserProxyAgent("user_proxy", human_input_mode="NEVER", max_consecutive_auto_reply=0)

user_proxy.initiate_chat(
    image_agent,
    message="""Describe what is in this image?
<img https://github.com/ag2ai/ag2/blob/main/website/docs/user-guide/models/assets/chat-example.png>.""",
)
```

---

### 🧠 Example Output

```
Gemini Vision (to user_proxy):

The image appears to be a screenshot of a chat interface, likely from a customer service or support application. Here's a breakdown of what I can see:

* **Chat Bubbles:** A series of chat messages between a user and an agent.
* **Avatars / Names:** Visual cues to differentiate message sources (alignment, color, avatars).
* **Input Field:** A text input at the bottom for user interaction.
* **Interface Elements:** Includes reaction buttons and a report option.

In summary, it depicts a typical customer support chat interface, emphasizing clear communication and usability.
```

---

## 🧩 Summary

| **Capability**               | **Gemini Feature**            |
| ---------------------------- | ----------------------------- |
| Text Generation              | ✅ Supported                   |
| Code Assistance              | ✅ Supported                   |
| Function Calling             | ✅ Supported                   |
| Structured Output            | ✅ Supported                   |
| Vision / Image Understanding | ✅ Supported                   |
| Multi-Agent Orchestration    | ✅ Supported via AG2 framework |

> **💭 Note:**
> If Gemini models were people, *Gemini Flash* would be your quick, witty assistant for everyday reasoning — while *Gemini Pro* is the quiet genius you call for deep, multi-step problems.

---

