# Katkıda Bulunma Rehberi (Contributing)

Yeni Türkçe AI slop kalıpları, TDK yazım kuralları, bağlam profilleri, HTML Stüdyo iyileştirmeleri ve hata düzeltmeleri için katkılar memnuniyetle karşılanır.

## Geliştirme Ortamı

1. Repoyu fork edip klonlayın.
2. Kurulum betiğini çalıştırın:
   - Windows: `.\setup.ps1`
   - macOS / Linux: `bash ./setup.sh`
3. Pull request açmadan önce testleri çalıştırın:
   ```bash
   pytest -v
   ```

## Güvenlik ve Kalite İlkeleri

Tüm katkılar şu temel ilkeleri korumalıdır:

- **Yol Güvenliği (Path Safety):** `slop_sessions/` altındaki tüm dosya erişimlerinde `safe_join()` kullanın; dizin dışına çıkış (`../`) engellenmelidir.
- **Yerel Sunucu Sınırı:** HTML Stüdyo HTTP sunucusu yalnızca `127.0.0.1` arayüzünü dinler (`0.0.0.0` yasaktır). Her `POST` isteği oturuma özel CSRF token doğrulamasından geçer.
- **XSS Korumalı HTML Stüdyosu:** `studio_html.py` katı CSP başlıklarına uyar; tüm DOM düğümleri `document.createElement` ve `textContent` ile üretilir (`innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `alert`, `confirm`, `prompt` kullanılmaz).
- **Anlam Koruma:** Deterministik `quick_clean_text()` yalnızca kesin yazım ve noktalama düzeltmeleri yapar; yazarın anlamını veya sesini tahmine dayalı olarak değiştirmez.
- **Skill Senkronizasyonu:** Bir `SKILL.md` veya referans dosyasını güncellediğinizde `skills/`, `.agents/skills/` ve `.claude/skills/` kopyalarını eşzamanlı güncelleyin.
