# 🧰 Tools and Functions

**Tools** memberikan kemampuan khusus kepada agen, memungkinkan mereka untuk melakukan tindakan dan mengambil keputusan di lingkungan **Group Chat**.
Layaknya profesional dunia nyata yang menggunakan alat untuk menyelesaikan tugas tertentu, agen **AG2** menggunakan tools untuk memperluas fungsionalitas mereka di luar percakapan biasa.

---

## 💡 Why Tools Matter in a Group Chat

| Tujuan                       | Penjelasan                                                                                              |
| ---------------------------- | ------------------------------------------------------------------------------------------------------- |
| **Specialized Actions**      | Agen dapat melakukan tugas khusus seperti pemrosesan data, perhitungan, atau mengakses sistem eksternal |
| **Structured Data Exchange** | Tools menyediakan cara yang konsisten untuk bertukar informasi terstruktur antar agen                   |
| **Workflow Control**         | Tools dapat mengarahkan alur percakapan dan menentukan agen berikutnya                                  |
| **Enhanced Capabilities**    | Tools memperluas kemampuan agen, membuatnya lebih cerdas dan berguna                                    |

---

## 🧩 ReplyResult: The Key to Tool Operations

Komponen inti dari tools adalah objek **`ReplyResult`**, yang merepresentasikan hasil dari operasi sebuah tool.

| Properti                         | Deskripsi                                                      |
| -------------------------------- | -------------------------------------------------------------- |
| `message`                        | Respons teks yang akan ditampilkan dalam percakapan            |
| `target` *(opsional)*            | Menentukan agen berikutnya yang akan berbicara                 |
| `context_variables` *(opsional)* | Menyimpan state bersama yang akan dibahas di bagian berikutnya |

Struktur sederhana ini memungkinkan tools untuk **berkomunikasi hasil** sekaligus **mengarahkan alur percakapan**.

---

## 🆚 Perbedaan Penting: Swarm vs Group Chat

> **PENTING**: Sistem Professional Writing Team MVP menggunakan **Swarm Orchestration**, bukan Group Chat.
> **Tools dalam Swarm**: Menggunakan pattern `SwarmResult` bukan `ReplyResult`.

### 🔄 SwarmResult (Yang Dipakai Sistem Ini)
Sistem Professional Writing Team menggunakan `SwarmResult` dari Swarm Orchestration:

```python
# Tools dalam sistem ini
from autogen import SwarmResult

def save_draft(draft: str, context_variables: dict) -> SwarmResult:
    return SwarmResult(
        values="Draft saved",
        context_variables={"iteration_count": 1, ...}
    )
```

### 📄 ReplyResult (Group Chat Pattern - Tidak Dipakai)
```python
# Untuk Group Chat (HANYA DIPAKAI)
from autogen.agentchat.group import ReplyResult

def classify_query(query: str) -> ReplyResult:
    return ReplyResult(
        message="This appears to be a technical issue."
    )
```

### 🎯 Rekomendasi Untuk Sistem Ini

✅ **Terus Gunakan SwarmResult** - Sudah konsisten dengan sistem
✅ **Fokus pada update_agent_state_before_reply** - Benar untuk Swarm
✅ **Hindari Group Chat patterns** - Akan menyebabkan confusion

---

## 🛠️ Implementing Swarm Tools (NOT Group Chat)

### 📘 Creating a Simple Tool

Berikut contoh bagaimana kita menambahkan *tool* ke dalam **triage agent** dari contoh sebelumnya.

```python
from autogen import ConversableAgent, LLMConfig
from autogen.agentchat.group import ReplyResult, AgentNameTarget
from dotenv import load_dotenv
import os
load_dotenv()

# Define a query classification tool
def classify_query(query: str) -> ReplyResult:
    """Classify a user query as technical or general."""

    # Simple keyword-based classification
    technical_keywords = ["error", "bug", "broken", "crash", "not working", "shutting down"]

    if any(keyword in query.lower() for keyword in technical_keywords):
        return ReplyResult(
            message="This appears to be a technical issue."
        )
    else:
        return ReplyResult(
            message="This appears to be a general question.",
        )

# Create the triage agent with the tool
llm_config = LLMConfig(
    config_list={
        "api_type": "openai",
        "model": "gpt-5-nano",
        "api_key": os.getenv("OPENAI_API_KEY")
    }
)

triage_agent = ConversableAgent(
    name="triage_agent",
    system_message="""You are a triage agent. For each user query,
    identify whether it is a technical issue or a general question.
    Use the classify_query tool to categorize queries and route them appropriately.
    Do not provide suggestions or answers, only route the query.""",
    functions=[classify_query],
    llm_config=llm_config
)
```

Dengan menambahkan fungsi **`classify_query`**, kita memberi agen kemampuan untuk **mengklasifikasikan pertanyaan secara eksplisit** dan mengembalikan hasil yang bisa digunakan oleh **Group Manager** untuk menentukan agen berikutnya.

---

## 🧾 Enhancing Tools with Type Annotations

Kita dapat memperbaiki *tool* dengan menambahkan **type annotations** dan **docstring** agar lebih mudah dipahami oleh LLM.

```python
from typing import Annotated
from autogen.agentchat.group import ReplyResult, AgentNameTarget

def classify_query(
    query: Annotated[str, "The user query to classify"],
) -> ReplyResult:
    """
    Classify a user query as technical or general.

    Technical queries involve hardware problems, software errors, system crashes, etc.
    General queries involve information requests, conceptual questions, etc.
    """
    technical_keywords = ["error", "bug", "broken", "crash", "not working", "shutting down"]

    if any(keyword in query.lower() for keyword in technical_keywords):
        return ReplyResult(
            message="This appears to be a technical issue."
        )
    else:
        return ReplyResult(
            message="This appears to be a general question.",
        )
```

Anotasi dan dokumentasi membantu LLM **memahami kapan dan bagaimana** menggunakan *tool* dengan benar.

---

## 🔀 Directing Conversation Flow with Tools

Salah satu kekuatan terbesar tools adalah kemampuannya untuk **mengontrol arah percakapan** dengan menentukan agen berikutnya menggunakan parameter **`target`**.

---

### 🎯 Using the `target` Parameter

Kita dapat memperbarui fungsi **`classify_query`** untuk **mengatur agen tujuan** berdasarkan hasil klasifikasi:

```python
from typing import Annotated
from autogen.agentchat.group import ReplyResult, AgentNameTarget

def classify_query(
    query: Annotated[str, "The user query to classify"],
) -> ReplyResult:
    """
    Classify a user query as technical or general.

    Technical queries involve hardware problems, software errors, system crashes, etc.
    General queries involve information requests, conceptual questions, etc.
    """
    technical_keywords = ["error", "bug", "broken", "crash", "not working", "shutting down"]

    if any(keyword in query.lower() for keyword in technical_keywords):
        return ReplyResult(
            message="This appears to be a technical issue.",
            target=AgentNameTarget("technical_support_agent")  # Route to technical support
        )
    else:
        return ReplyResult(
            message="This appears to be a general question.",
            target=AgentNameTarget("general_support_agent")  # Route to general support
        )
```

---

## 🧠 Complete Example

Berikut versi lengkap yang memperluas contoh **Group Chat** sebelumnya, kali ini dengan **tool-enhanced triage agent**.

```python
from typing import Annotated
from autogen import ConversableAgent, LLMConfig
from autogen.agentchat import initiate_group_chat
from autogen.agentchat.group.patterns import AutoPattern
from autogen.agentchat.group import ReplyResult, AgentNameTarget
from dotenv import load_dotenv
import os
load_dotenv()

# Define the query classification tool
def classify_query(
    query: Annotated[str, "The user query to classify"]
) -> ReplyResult:
    """Classify a user query as technical or general."""
    technical_keywords = ["error", "bug", "broken", "crash", "not working", "shutting down"]

    if any(keyword in query.lower() for keyword in technical_keywords):
        return ReplyResult(
            message="This appears to be a technical issue. Routing to technical support...",
            target=AgentNameTarget("tech_agent")
        )
    else:
        return ReplyResult(
            message="This appears to be a general question. Routing to general support...",
            target=AgentNameTarget("general_agent")
        )

# Create the agents
llm_config = LLMConfig(
    config_list={"api_type": "openai", "model": "gpt-5-nano", "api_key": os.getenv("OPENAI_API_KEY")}
)

triage_agent = ConversableAgent(
    name="triage_agent",
    system_message="""You are a triage agent. For each user query,
    identify whether it is a technical issue or a general question.
    Use the classify_query tool to categorize queries and route them appropriately.
    Do not provide suggestions or answers, only route the query.""",
    functions=[classify_query],
    llm_config=llm_config
)

tech_agent = ConversableAgent(
    name="tech_agent",
    system_message="""You solve technical problems like software bugs
    and hardware issues. After analyzing the problem, use the provide_technical_solution
    tool to format your response consistently.""",
    llm_config=llm_config
)

general_agent = ConversableAgent(
    name="general_agent",
    system_message="You handle general, non-technical support questions.",
    llm_config=llm_config
)

user = ConversableAgent(name="user", human_input_mode="ALWAYS")

pattern = AutoPattern(
    initial_agent=triage_agent,
    agents=[triage_agent, tech_agent, general_agent],
    user_agent=user,
    group_manager_args={"llm_config": llm_config}
)

result, context, last_agent = initiate_group_chat(
    pattern=pattern,
    messages="My laptop keeps shutting down randomly. Can you help?",
    max_rounds=10
)
```

---

## 🧾 Example Output

```
user: My laptop keeps shutting down randomly. Can you help?

Next speaker: triage_agent
triage_agent:
***** Suggested tool call: classify_query *****
Arguments: {"query":"My laptop keeps shutting down randomly. Can you help?"}

Next speaker: _Group_Tool_Executor
_Group_Tool_Executor:
This appears to be a technical issue. Routing to technical support...

Next speaker: tech_agent
tech_agent:
It sounds like your laptop is experiencing unexpected shutdowns...
```

---

## 🪜 Next Steps

Setelah memahami bagaimana agen dapat **menggunakan tools** untuk melakukan aksi dan **mengatur alur percakapan**, langkah berikutnya adalah mempelajari **Context Variables**.

Dengan **Context Variables**, agen dapat:

* Membuat dan menginisialisasi state bersama
* Membaca dan memperbarui informasi kontekstual
* Meneruskan data antar agen
* Mengombinasikan tools dan context untuk menciptakan workflow yang lebih kuat

Pemahaman ini akan menjadi dasar untuk bagian **Handoffs and Transitions**, yang membahas kontrol lanjutan atas alur percakapan antar agen.

---

## 🔄 Diagram Alur Percakapan (Mermaid)

```mermaid
sequenceDiagram
    participant User
    participant Triage_Agent
    participant Tool_Executor
    participant Tech_Agent

    User->>Triage_Agent: My laptop keeps shutting down randomly.
    Triage_Agent->>Tool_Executor: Call classify_query(query)
    Tool_Executor-->>Triage_Agent: "This appears to be a technical issue."
    Triage_Agent-->>Tech_Agent: Routing to technical support...
    Tech_Agent->>User: Provides troubleshooting steps
```

---

## 🧮 Tabel Alur Percakapan

| Langkah | Dari          | Ke            | Aksi                                  |
| ------- | ------------- | ------------- | ------------------------------------- |
| 1       | User          | Triage Agent  | Mengirim pertanyaan tentang laptop    |
| 2       | Triage Agent  | Tool Executor | Memanggil tool `classify_query`       |
| 3       | Tool Executor | Triage Agent  | Mengembalikan hasil klasifikasi       |
| 4       | Triage Agent  | Tech Agent    | Mengarahkan percakapan ke agen teknis |
| 5       | Tech Agent    | User          | Memberikan solusi troubleshooting     |

---

