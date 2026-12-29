# Spec Writer skill

[English](README.md) · Türkçe

## Güncel 3.4.0 inceleme politikası

R-BYW-17 artık varsayılan bir tam bağımsız kör okuyucu ve bir temiz kararlı tur ister. Gereksinim/senaryo/gerçek PNG/mimari kapsamı, gerçek onaylar ve kaydedilmiş ZIP kontrolleri zorunlu kalır. Düzenlenmiş 3.3 paket/sonuçları kendi politikası ve geçmişiyle korunur. Güncel referansları kullanın; aşağıdaki eski sürüm notları özgün sürümlerini anlatır.


## Kapsam
Claude Code ve Codex için ortak, modele dönük giriş. Yalnız ilgili referansları okur
ve plugin'in sahip olduğu runtime'ı çağırır. Skill'e ait bağımlılık veya executable yoktur.
Kurulum, geçiş, eval kapıları ve testler için [plugin rehberini](../../README.tr.md) kullanın.
Kullanıcının diliyle yanıt verir; varsayılan Türkçedir. Kural gövdesi İngilizcedir.

## Çalışma profilleri
3.2.0; Lite / Yalın, Plus / Gelişmiş, Pro / Yetkin, Max / Doruk ve Ultra / Üstün seviyelerini özel çalışma yoğunluğu seçimi olarak ekler. Kullanıcının seçiminden önce tek öneri kartı sunulur. Hazırlık, deneme bütçeleri, host kapasitesi ve sağlayıcı ailesindeki model önerileri değişir; tüm kapsamı okuyan üç okuyucu, iki temiz final turu ve insan onayı ortaktır. `hafif/standart/tam` belge profilleri ayrı kalır. Yalnız ilgili akışta [work-profiles](references/work-profiles.md) okunur; runtime otomatik model seçmez veya sağlayıcı subprocess'i başlatmaz. Paket keşfi ve sentetik testler native yürütme veya ölçülmüş tasarruf değildir.

3.2.1, Codex 0.160.0 sondalarından sonra native Codex manifest seçimini ve taşınabilir Windows hook başlatmayı düzeltir. Etkin host manifesti `.codex-plugin/plugin.json`; taşınabilir metadata `metadata/agent-plugin.json` içindedir. Beş profilli protokol, 22 kuralın tamamı ve mevcut kalite kapıları değişmez. Güncel tam plugin paketini kullanın; native güven/olay yürütmesi ve sağlayıcı maliyeti kendi kanıtlarını gerektirmeye devam eder.

3.2.2 her tam okuyucu kaynağını dosya hash başına bir kez saklar ve pointer bağlarını korur. O tarihsel sürüm protocol 3.2 kullanır; güncel çalışma protocol 3.4 ve bağlı gerçek yürütme teyidi kullanır; düzenlenmiş 3.3 kayıtları özgün kabulüyle korunur; tarihsel paketler açık salt okunur uyumluluktur.

## 3.3 seçici rotalar ve kabul
Yalnız ihtiyaç olduğunda [intake/kapasite](references/work-profiles.md), [native dispatch](references/dispatch.md) veya [model/maliyet](references/models.md) okunur. Protocol 3.3 roller ve oracle kabulünü bağlar; paket kaynakları tam kalır. read-reference tek çağrıda yinelenen kimlik seçeneklerini destekler. Plugin kökündeki scripts/check.py etkilenen kontrolleri seçer ve kararlı final suite'i bir kez çalıştırır; güncel handoff bir tam okuyucu/bir temiz tur kullanır; diğer kapılar korunur.
