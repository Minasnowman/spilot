# 🧠 Group Chat Orchestration in AG2

Group Chat orchestration di **AG2** memungkinkan **beberapa agen** berkolaborasi dalam konteks bersama, menciptakan **workflow dinamis dan kompleks** yang melampaui interaksi dua agen atau urutan linear.

---

## 🎯 Purpose and Benefits

| Keuntungan                   | Deskripsi                                                                       |
| ---------------------------- | ------------------------------------------------------------------------------- |
| **Streamlined coordination** | Mengelola banyak agen dengan kode minimal dan interaksi fleksibel               |
| **Specialized expertise**    | Setiap agen memiliki keahlian khusus sesuai tugasnya                            |
| **Dynamic collaboration**    | Agen dapat berinteraksi dan merespons informasi baru secara adaptif             |
| **Flexible handoffs**        | Kontrol dapat berpindah antar agen sesuai konteks atau instruksi eksplisit      |
| **Safety guardrails**        | Mekanisme pengawasan internal menjaga agar agen tetap dalam batas operasi       |
| **Shared context**           | Semua agen bekerja dalam konteks percakapan yang sama untuk menjaga kontinuitas |
| **Scalable complexity**      | Menambah kemampuan baru cukup dengan menambah agen spesialis                    |

---

## ⚙️ Core Components

| Komponen              | Deskripsi                                                       |
| --------------------- | --------------------------------------------------------------- |
| **Agents**            | Agen yang dapat diajak berbicara dan menjalankan tugas tertentu |
| **Patterns**          | Menentukan giliran dan cara agen berinteraksi                   |
| **Handoffs**          | Mengontrol bagaimana agen saling menyerahkan kendali            |
| **Guardrails**        | Mekanisme pengaman untuk mengontrol perilaku agen               |
| **Context Variables** | Variabel konteks bersama yang dibagikan antar agen              |

---

## 🧩 Step-by-Step Guide: Creating a Simple Group Chat

Contoh berikut membuat sistem Group Chat sederhana dengan tiga agen:

* **Triage Agent** → menentukan kategori masalah
* **Technical Support Agent** → menangani masalah teknis
* **General Support Agent** → menangani pertanyaan umum

---

### 1. Import Modules and Configure the LLM

```python
from autogen import ConversableAgent, LLMConfig
from autogen.agentchat import initiate_group_chat
from autogen.agentchat.group.patterns import AutoPattern
from dotenv import load_dotenv
import os

load_dotenv()

llm_config = LLMConfig(
    config_list={
        "api_type": "openai",
        "model": "gpt-5-nano",
        "api_key": os.getenv("OPENAI_API_KEY")
    }
)
```

---

### 2. Create Specialized Agents

```python
triage_agent = ConversableAgent(
    name="triage_agent",
    system_message="""You are a triage agent. For each user query,
    identify whether it is a technical issue or a general question. Route
    technical issues to the tech agent and general questions to the general agent.
    Do not provide suggestions or answers, only route the query.""",
    llm_config=llm_config
)

tech_agent = ConversableAgent(
    name="tech_agent",
    system_message="""You solve technical problems like software bugs
    and hardware issues.""",
    llm_config=llm_config
)

general_agent = ConversableAgent(
    name="general_agent",
    system_message="You handle general, non-technical support questions.",
    llm_config=llm_config
)
```

---

### 3. Create a User Agent

```python
user = ConversableAgent(name="user", human_input_mode="ALWAYS")
```

---

### 4. Define the Conversation Pattern

```python
pattern = AutoPattern(
    initial_agent=triage_agent,  # Agent that starts the conversation
    agents=[triage_agent, tech_agent, general_agent],
    user_agent=user,
    group_manager_args={"llm_config": llm_config}
)
```

---

### 5. Start the Group Chat

```python
result, context, last_agent = initiate_group_chat(
    pattern=pattern,
    messages="My laptop keeps shutting down randomly. Can you help?",
    max_rounds=10
)
```

---

## 🧭 What Happens During Execution

Diagram berikut memperlihatkan bagaimana **alur percakapan** berlangsung di sistem triage sederhana:

```mermaid
sequenceDiagram
    participant User
    participant Triage_Agent
    participant Tech_Agent
    participant General_Agent

    User->>Triage_Agent: My laptop keeps shutting down randomly. Can you help?
    Triage_Agent-->>Tech_Agent: Routing to tech agent.
    Tech_Agent->>User: Provides troubleshooting steps
    User->>Tech_Agent: Thank you
    Tech_Agent->>User: You're welcome! Need further help?
```

---

## 💻 Complete Code Example

```python
from autogen import ConversableAgent, LLMConfig
from autogen.agentchat import initiate_group_chat
from autogen.agentchat.group.patterns import AutoPattern
from dotenv import load_dotenv
import os

load_dotenv()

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
    identify whether it is a technical issue or a general question. Route
    technical issues to the tech agent and general questions to the general agent.
    Do not provide suggestions or answers, only route the query.""",
    llm_config=llm_config
)

tech_agent = ConversableAgent(
    name="tech_agent",
    system_message="""You solve technical problems like software bugs
    and hardware issues.""",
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

## ▶️ How to Run This Example

1. **Simpan kode** ke file, misalnya `triage_chat.py`
2. **Atur API key** di environment variable (`OPENAI_API_KEY`)
3. **Instal AG2**

   ```bash
   pip install ag2[openai]
   ```
4. **Jalankan script**

   ```bash
   python triage_chat.py
   ```

---

## 🧾 Example Output

```
user: My laptop keeps shutting down randomly. Can you help?

Next speaker: triage_agent
triage_agent: Routing to tech agent.

Next speaker: tech_agent
tech_agent: 
Certainly! A laptop shutting down randomly can be caused by several issues...
(steps omitted for brevity)

user: Thank you
tech_agent: You're welcome! If you have more questions, feel free to ask.
```

---

## 🪜 Next Steps

Pelajari lebih dalam fitur-fitur berikut untuk meningkatkan kemampuan orkestrasi:

| Topik                        | Deskripsi                                                                                                         |
| ---------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| **Tools and Functions**      | Cara agen menggunakan fungsi untuk menjalankan aksi dan mengembalikan hasil                                       |
| **Context Variables**        | Membagikan dan mempertahankan state di antara agen                                                                |
| **Handoffs and Transitions** | Mengontrol peralihan antar agen, baik otomatis maupun manual                                                      |
| **Guardrails**               | Menambahkan sistem keamanan dan pemantauan agar agen tetap aman                                                   |
| **Patterns**                 | Menjelajahi berbagai pola orkestrasi seperti `AutoPattern`, `RoundRobinPattern`, `RandomPattern`, `ManualPattern` |

---

## 🧩 Diagram Overview (in Table Form)

| Langkah | Dari         | Ke           | Aksi                                                                  |
| ------- | ------------ | ------------ | --------------------------------------------------------------------- |
| 1       | User         | Triage Agent | Mengirim pertanyaan “My laptop keeps shutting down randomly.”         |
| 2       | Triage Agent | Tech Agent   | Menentukan bahwa masalah bersifat teknis dan meneruskan ke Tech Agent |
| 3       | Tech Agent   | User         | Memberikan solusi troubleshooting                                     |
| 4       | User         | Tech Agent   | Mengucapkan terima kasih                                              |
| 5       | Tech Agent   | User         | Menawarkan bantuan lanjutan                                           |

---

Inilah versi **Markdown siap pakai** dengan **diagram mermaid** dan **tabel alur** — cocok untuk dokumentasi teknis, blog, atau README proyek AG2-mu.
