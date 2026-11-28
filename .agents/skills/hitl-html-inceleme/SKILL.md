---
name: hitl-html-inceleme
description: >
  Türkçe tekli veya çoklu metinleri etkileşimli yerel HTML Stüdyosunda açıp kullanıcının metin
  seçerek satır içi yorum ve rephrase talebi bırakmasıyla artımlı (incremental) human-in-the-loop
  revizyon yürütür. Kullanıcı geri bildirimli düzeltme, çoklu metin incelemesi, diff karşılaştırması
  veya seçili cümle rephrase akışı istediğinde kullan.
---

# Human-in-the-Loop (HITL) HTML İnceleme ve Artımlı Revizyon Akışı

Bu skill, tek seferde metni baştan yazıp dayatmak yerine **insanı döngüde tutarak (`v1 -> v2 -> v3`)** seçili metin parçaları üzerinde yorum ve rephrase ile ilerlemeni sağlar.

## Ne Zaman Kullanılır?
- Kullanıcı birden fazla metni (örneğin uygulama ekran metinleri, blog bölümleri, landing page blokları) topluca incelemek istediğinde.
- Kullanıcı bir HTML sayfasında metinleri görüp istediği cümleyi fareyle seçip *"burayı böyle yap"*, *"şurayı kısalt"*, *"buna 3 farklı rephrase öner"* diyerek adım adım ilerlemek istediğinde.
- Önce/sonra kelime bazlı **Diff** ve doğallık skoru ilerlemesi takip edilmek istendiğinde.

---

## 5 Adımlı Artımlı (Incremental) Çalışma Protokolü

### Adım 1: İnceleme Oturumunu ve HTML Stüdyosunu Başlat
Kullanıcının verdiği tek veya çoklu metinleri bağlam ve kilitli terimleriyle oturuma kaydet:
- **MCP ile:** `create_review_session(title=..., blocks=[{"label": ..., "context": ..., "tone": ..., "locked_terms": [...], "text": ...}])`
- **CLI ile:**
  ```powershell
  .\.venv\Scripts\python.exe -m turkce_slop.cli init-session --title "<Başlık>" --blocks-json blocks.json
  ```
- Canlı tarayıcı deneyimi (otomatik kaydetme + tek tık yenileme) için kullanıcıya şu komutu veya çalışan loopback adresini (`127.0.0.1`) sun:
  ```powershell
  .\.venv\Scripts\python.exe -m turkce_slop.cli studio --session-id <session_id> --open
  ```
- Sunucu açmadan incelemek isterse üretilen statik `slop_sessions/<session_id>/review.html` dosyasının yolunu paylaş.

### Adım 2: Kullanıcının Seçili Yorumlarını ve Rephrase İsteklerini Oku
Kullanıcı HTML Stüdyosunda istediği metin parçalarını seçip yorumlarını ekledikten sonra ("yorumları bıraktım, düzelt" dediğinde veya geri bildirim paketini yapıştırdığında):
- **MCP ile:** `read_session_feedback(session_id="<session_id>")`
- **CLI ile:**
  ```powershell
  .\.venv\Scripts\python.exe -m turkce_slop.cli read-feedback <session_id>
  ```

### Adım 3: Cerrahi Artımlı Düzeltme ve Rephrase Üretimi
Her açık yorumu (`open_comments`) işlem tipine (`action`) göre uygula:
- **`duzelt` / `kisalt` / `genislet` / `ton_degistir` / `ozel`:** Yalnızca ilgili parçayı ve onunla bağlantılı akışı düzelt; kullanıcının dokunmadığı güçlü cümleleri koru.
- **`koru`:** O parçaya kesinlikle dokunma.
- **`rephrase`:** Metni tek başına ezme! Seçili parça (`start`, `end`, `selected_text`) için istenen stilde (`sadelestir`, `dogallastir`, `samimi`, `kurumsal`, `vurucu`, `genislet`) **2-4 net alternatif** üret ve oturuma ekle:
  - **MCP ile:** `propose_rephrase_variants(session_id=..., block_id=..., start=..., end=..., original_span=..., candidates=[...])`
  - **CLI ile:** `turkce-slop add-rephrases <session_id> --block-id <block_id> --start <S> --end <E> --candidates-json adaylar.json`

### Adım 4: Yeni Revizyonu Kaydet ve Doğrula
Düzenlediğin her bloğu önce `analyze_turkish_text` ile kontrol et, sonra yeni sürüm (`v2`, `v3`...) olarak işle:
- **MCP ile:** `apply_incremental_revision(session_id=..., block_id=..., new_text=..., summary=..., resolved_comment_ids=[...], agent_note=...)`
- **CLI ile:**
  ```powershell
  .\.venv\Scripts\python.exe -m turkce_slop.cli apply-revision <session_id> --block-id <block_id> --file revize.txt --resolve-comments "c-abc123" --summary "Giriş klişeleri temizlendi"
  ```
Bu adım `session.json` ve statik `review.html` dosyalarını otomatik günceller, kelime bazlı diff oluşturur ve skor artışını kaydeder.

### Adım 5: Sonraki Tur İçin Geri Bildirim İste
Kullanıcıya kısa bir özet ver:
- Hangi yorumların çözüldüğünü (`comment_id` + kısa açıklama)
- Skor değişimini (ör. `42 -> 91`)
- Kağıt altına kaç yeni Rephrase önerisi eklendiğini
- Üst şeritteki **`Yenile`** ve **`Fark`** düğmeleriyle kelime farkını ve Rephrase önerilerini görüp isterse yeni bir cümle seçerek devam edebileceğini belirt.
