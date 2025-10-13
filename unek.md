Ya, default tetap plan_only.

Alasan kuat:

Kecepatan rilis: UI sidebar + kontrak API siap jalan tanpa menunggu OAuth/verifikasi kompleks.
Risiko rendah: tidak perlu menyimpan token/refresh token; permukaan serangan dan audit lebih sederhana.
Review/publishing lebih mudah: scope minimal (Spreadsheet + UrlFetch), lebih kecil friksi verifikasi add-on.
Safety by default: selalu preview + konfirmasi sebelum apply; undo via revision history aman.
Observability jelas: sesi/plan terstruktur tanpa beban eksekusi server-side.
Jika bukan plan_only (google backend):

Butuh OAuth/Service Account, token storage/rotation, policy keamanan, dan verifikasi Google yang memakan waktu.
Compliance & audit bertambah (PII, token at-rest, incident response).
Kompleksitas eksekusi (quota Sheets API, exponential backoff, partial failure recovery) pindah ke backend.
Kapan wajar pindah dari plan_only:

Kebutuhan eksekusi server-side: job berat/panjang, scheduling, autosave, lintas spreadsheet multi-user dengan akses domain.
Audit/kepatuhan yang mensyaratkan semua aksi tereksekusi dari server dengan kontrol ketat.
Konsistensi lintas platform (nanti Excel) dengan satu eksekutor backend.
Guardrail jika suatu saat aktifkan google|excel:

Toggle non-default via config, per-tenant.
HMAC/API key wajib, rate limiting, idempotency key, retry + jitter.
/v1/validate diaktifkan dulu, baru /v1/execute.
Batasi operasi destruktif kecuali ada explicit confirmation token.
Kesimpulan: tetapkan plan_only sebagai default sekarang, siapkan toggle ke google|excel tanpa switching otomatis. Revisit keputusan saat ada kebutuhan eksekusi server-side yang nyata (dan setelah UI + observability stabil).