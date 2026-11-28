# Hızlı Başvuru: %100 Keyword-Lock Protokolü

1. **Kilit Listesi:** Temizlik öncesi tüm zorunlu SEO/ASO/marka terimlerini listele (`primary` + `secondary`).
2. **Silme / Eş Anlamlı Yasağı:** `bütçe takibi` kilitliyse `finans yönetimi` ile değiştirme; `bütçe takibini` veya `bütçe takibinde` biçiminde doğal Türkçe ekle koru.
3. **Doğal Cümle İçi Yerleşim:**
   - Kötü (Slop + Stuffing): *"Günümüzün hızla değişen dünyasında bütçe takibi artık parmaklarının ucunda — çevrim dışı bütçe takibi kusursuz bir deneyim sunar!"*
   - İyi (Keyword-Safe Doğal Türkçe): *"Bütçe takibini çevrim dışı yap; günlük harcamanı 3 saniyede gir ve ay sonunda paranın nereye gittiğini tek ekranda gör."*
4. **Doğrulama Komutu:**
   ```powershell
   .\.venv\Scripts\python.exe -m turkce_slop.cli verify-keywords --before eski.txt --after yeni.txt --keywords "bütçe takibi,çevrim dışı" --context pazarlama --strict
   ```
5. **Geçiş Kriteri:** `retention_pct == 100.0`, `lost_keywords == []`, `stuffing_alerts == []`, `after_naturalness_score >= 85`, `error` sayısı `0`.
