# Requirements Document

## Introduction

Sistem ini adalah MVP (Minimum Viable Product) untuk tim penulis profesional berbasis AI menggunakan AG2 (AutoGen) dengan Gemini API. Sistem ini mensimulasikan workflow tim penulis profesional yang terdiri dari Assistant (koordinator), Writer (penulis), Critic (reviewer), dan QA (quality assurance) yang bekerja secara kolaboratif untuk menghasilkan konten berkualitas tinggi.

## Glossary

- **System**: Professional Writing Team MVP - sistem multi-agent untuk kolaborasi penulisan
- **Assistant_Agent**: Agen koordinator yang mengelola workflow dan komunikasi antar agen
- **Writer_Agent**: Agen penulis yang membuat draft konten
- **Critic_Agent**: Agen reviewer yang memberikan feedback konstruktif
- **QA_Agent**: Agen quality assurance yang melakukan pengecekan akhir
- **Context_Variables**: Shared memory untuk menyimpan state workflow (draft, feedback, iteration)
- **Handoff**: Mekanisme transfer kontrol dari satu agen ke agen lain
- **Tool**: Function yang memperluas kemampuan agen
- **Gemini_API**: Google's Gemini API untuk LLM capabilities
- **AG2**: AutoGen framework untuk multi-agent orchestration

## Requirements

### Requirement 1

**User Story:** Sebagai user, saya ingin sistem dapat menerima brief penulisan dan menghasilkan konten final yang telah melalui proses review dan QA, sehingga saya mendapatkan konten berkualitas tinggi tanpa harus mengelola setiap tahap secara manual.

#### Acceptance Criteria

1. WHEN user memberikan writing brief, THE System SHALL menerima input berupa topik, target audience, tone, dan panjang konten yang diinginkan
2. WHEN brief diterima, THE System SHALL menginisialisasi Context_Variables dengan brief details dan status workflow
3. WHEN workflow dimulai, THE Assistant_Agent SHALL mengkoordinasikan seluruh proses dari drafting hingga final approval
4. WHEN konten final selesai, THE System SHALL mengembalikan hasil akhir beserta metadata (iteration count, feedback history)
5. WHERE user meminta revisi, THE System SHALL dapat memproses revisi request dan mengulangi workflow yang sesuai

### Requirement 2

**User Story:** Sebagai Assistant Agent, saya ingin dapat mengkoordinasikan workflow antar agen dengan jelas, sehingga setiap agen tahu kapan giliran mereka bekerja dan apa yang harus dilakukan.

#### Acceptance Criteria

1. WHEN workflow dimulai, THE Assistant_Agent SHALL menganalisis brief dan menentukan strategi penulisan
2. WHEN strategi ditentukan, THE Assistant_Agent SHALL melakukan handoff ke Writer_Agent dengan instruksi yang jelas
3. WHEN Writer_Agent selesai, THE Assistant_Agent SHALL menerima draft dan melakukan handoff ke Critic_Agent
4. WHEN Critic_Agent memberikan feedback, THE Assistant_Agent SHALL mengevaluasi apakah perlu iterasi atau lanjut ke QA
5. IF feedback memerlukan major revision, THEN THE Assistant_Agent SHALL melakukan handoff kembali ke Writer_Agent dengan feedback
6. IF feedback minor atau approved, THEN THE Assistant_Agent SHALL melakukan handoff ke QA_Agent
7. WHEN QA_Agent selesai, THE Assistant_Agent SHALL menentukan apakah konten final atau perlu iterasi

### Requirement 3

**User Story:** Sebagai Writer Agent, saya ingin dapat membuat draft konten berdasarkan brief dan feedback, sehingga saya dapat menghasilkan konten yang sesuai dengan ekspektasi.

#### Acceptance Criteria

1. WHEN menerima brief dari Assistant_Agent, THE Writer_Agent SHALL menganalisis requirements (topik, audience, tone, length)
2. WHEN brief dipahami, THE Writer_Agent SHALL membuat draft konten yang memenuhi semua requirements
3. WHEN draft selesai, THE Writer_Agent SHALL menyimpan draft ke Context_Variables menggunakan save_draft tool
4. WHEN menerima feedback dari Critic_Agent, THE Writer_Agent SHALL merevisi draft berdasarkan feedback points
5. WHEN revisi selesai, THE Writer_Agent SHALL update draft di Context_Variables dan increment iteration counter

### Requirement 4

**User Story:** Sebagai Critic Agent, saya ingin dapat memberikan feedback konstruktif yang spesifik dan actionable, sehingga Writer dapat melakukan improvement yang tepat.

#### Acceptance Criteria

1. WHEN menerima draft dari Assistant_Agent, THE Critic_Agent SHALL membaca dan menganalisis draft secara menyeluruh
2. WHEN analisis selesai, THE Critic_Agent SHALL mengevaluasi draft berdasarkan kriteria: clarity, coherence, tone consistency, audience appropriateness, structure
3. WHEN evaluasi selesai, THE Critic_Agent SHALL memberikan feedback dalam format terstruktur (strengths, weaknesses, suggestions)
4. WHEN feedback dibuat, THE Critic_Agent SHALL menyimpan feedback ke Context_Variables menggunakan provide_feedback tool
5. IF draft memiliki major issues, THEN THE Critic_Agent SHALL merekomendasikan revision ke Writer_Agent
6. IF draft sudah baik dengan minor issues, THEN THE Critic_Agent SHALL merekomendasikan lanjut ke QA_Agent

### Requirement 5

**User Story:** Sebagai QA Agent, saya ingin dapat melakukan final check terhadap konten untuk memastikan tidak ada error dan memenuhi standar kualitas, sehingga konten yang dihasilkan siap untuk dipublikasikan.

#### Acceptance Criteria

1. WHEN menerima draft dari Assistant_Agent, THE QA_Agent SHALL melakukan comprehensive check (grammar, spelling, formatting, consistency)
2. WHEN check selesai, THE QA_Agent SHALL mengidentifikasi semua issues yang ditemukan
3. IF critical issues ditemukan, THEN THE QA_Agent SHALL reject draft dan merekomendasikan revision
4. IF minor issues ditemukan, THEN THE QA_Agent SHALL list issues dan merekomendasikan quick fix
5. IF no issues ditemukan, THEN THE QA_Agent SHALL approve draft sebagai final content
6. WHEN QA selesai, THE QA_Agent SHALL menyimpan QA report ke Context_Variables menggunakan final_check tool

### Requirement 6

**User Story:** Sebagai sistem, saya ingin dapat maintain state workflow menggunakan Context Variables, sehingga semua agen memiliki akses ke informasi terkini dan workflow dapat berjalan dengan koordinasi yang baik.

#### Acceptance Criteria

1. WHEN workflow dimulai, THE System SHALL menginisialisasi Context_Variables dengan fields: brief, draft, feedback_history, iteration_count, current_status
2. WHEN agen melakukan update, THE System SHALL memastikan Context_Variables ter-update secara konsisten
3. WHEN handoff terjadi, THE System SHALL meneruskan Context_Variables ke agen berikutnya
4. WHEN workflow selesai, THE System SHALL menyimpan final Context_Variables sebagai workflow history
5. WHERE agen membutuhkan informasi, THE System SHALL menyediakan akses read ke Context_Variables melalui tools atau system message templates

### Requirement 7

**User Story:** Sebagai sistem, saya ingin menggunakan Gemini API dengan API keys yang berbeda untuk setiap agen, sehingga dapat memanfaatkan multiple API keys dan menghindari rate limiting.

#### Acceptance Criteria

1. WHEN sistem diinisialisasi, THE System SHALL mengkonfigurasi 4 Gemini API keys berbeda untuk 4 agen
2. WHEN agen melakukan LLM call, THE System SHALL menggunakan API key yang sesuai dengan agen tersebut
3. IF satu API key mengalami rate limit, THEN THE System SHALL tetap dapat berfungsi dengan API keys lainnya
4. WHEN error terjadi pada satu agen, THE System SHALL log error dengan detail agen dan API key yang digunakan
5. WHERE diperlukan, THE System SHALL dapat mengkonfigurasi model Gemini yang berbeda untuk setiap agen (e.g., gemini-1.5-pro untuk Critic, gemini-2.0-flash-lite untuk Writer)

### Requirement 8

**User Story:** Sebagai sistem, saya ingin menggunakan DefaultPattern dengan explicit handoffs, sehingga workflow berjalan secara terstruktur dan predictable.

#### Acceptance Criteria

1. WHEN sistem diinisialisasi, THE System SHALL menggunakan DefaultPattern sebagai orchestration pattern
2. WHEN handoff didefinisikan, THE System SHALL menggunakan OnCondition dengan StringLLMCondition untuk conditional handoffs
3. WHEN agen selesai bekerja, THE System SHALL menggunakan set_after_work untuk menentukan default next agent
4. WHEN workflow berjalan, THE System SHALL memastikan hanya satu agen yang aktif pada satu waktu
5. WHERE handoff condition tidak terpenuhi, THE System SHALL menggunakan after_work behavior sebagai fallback

### Requirement 9

**User Story:** Sebagai developer, saya ingin sistem memiliki error handling yang robust, sehingga sistem dapat recover dari error dan memberikan informasi yang berguna untuk debugging.

#### Acceptance Criteria

1. WHEN LLM call gagal, THE System SHALL retry maksimal 2 kali dengan exponential backoff
2. IF retry gagal, THEN THE System SHALL log error detail dan mengembalikan error message yang informatif
3. WHEN tool execution gagal, THE System SHALL catch exception dan log error tanpa crash seluruh sistem
4. WHEN handoff gagal, THE System SHALL fallback ke default behavior atau terminate dengan graceful message
5. WHERE error terjadi, THE System SHALL menyimpan error log dengan timestamp, agen name, dan error details

### Requirement 10

**User Story:** Sebagai user, saya ingin dapat melihat progress workflow secara real-time, sehingga saya tahu apa yang sedang terjadi dan berapa lama lagi akan selesai.

#### Acceptance Criteria

1. WHEN workflow berjalan, THE System SHALL menampilkan current agent yang sedang bekerja
2. WHEN handoff terjadi, THE System SHALL menampilkan informasi handoff (from agent, to agent, reason)
3. WHEN tool dieksekusi, THE System SHALL menampilkan tool name dan hasil eksekusi
4. WHEN iteration terjadi, THE System SHALL menampilkan iteration count dan reason untuk iteration
5. WHEN workflow selesai, THE System SHALL menampilkan summary (total iterations, final status, time elapsed)

### Requirement 11

**User Story:** Sebagai sistem, saya ingin setiap agen memiliki akses ke shared knowledge base melalui RAG capability, sehingga agen dapat mengakses style guide, writing guidelines, dan previous writings untuk menghasilkan konten yang konsisten.

#### Acceptance Criteria

1. WHEN sistem diinisialisasi, THE System SHALL menyediakan RAG capability untuk akses ke knowledge base
2. WHEN agen membutuhkan referensi, THE System SHALL memungkinkan agen untuk query knowledge base melalui RAG
3. WHERE knowledge base berisi style guide, THE System SHALL memungkinkan agen mengakses style guide untuk consistency
4. WHERE knowledge base berisi previous writings, THE System SHALL memungkinkan agen mengakses previous writings sebagai referensi
5. WHEN agen melakukan query, THE System SHALL mengembalikan relevant information dari knowledge base dengan context

### Requirement 12

**User Story:** Sebagai sistem, saya ingin menggunakan update_agent_state hook untuk inject context ke system message, sehingga agen memiliki awareness terhadap current workflow state tanpa perlu explicit tool calls.

#### Acceptance Criteria

1. WHEN agen akan reply, THE System SHALL trigger update_agent_state hook sebelum LLM call
2. WHEN hook triggered, THE System SHALL update agent system message dengan current context (iteration, draft status, feedback summary)
3. WHEN system message updated, THE System SHALL menggunakan template dengan placeholders untuk context variables
4. WHERE context berubah, THE System SHALL memastikan system message selalu reflect latest state
5. WHEN agen membuat keputusan, THE System SHALL memastikan keputusan based on updated context awareness
