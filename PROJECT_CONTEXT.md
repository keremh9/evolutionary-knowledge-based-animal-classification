# EKBA – Proje Bağlamı ve Kalıcı Kurallar

> Her yeni görevden önce bu dosya okunmalıdır.

## Proje kimliği

- **Proje adı:** Evolutionary Knowledge-Based Animal Classification Agent (EKBA)
- **Ders:** Yapay Zeka ve Uzman Sistemler
- **Ekip:** 4 kişilik üniversite dönem projesi
- **Proje klasörü:** `EKBA_Animal_Classification/`
- **Ana notebook:** `EKBA_Animal_Classification.ipynb`
- **Dil / araçlar:** Python 3.12, Jupyter Notebook, Pandas, NumPy

## Amaç

Hayvanların özelliklerinden mantıksal çıkarım yapan klasik bir bilgi tabanlı ajan geliştirmek ve
genetik algoritma kullanarak aday kuralların en uygun kombinasyonunu belirlemek.

## Karşılaştırılacak yöntemler (ilerleyen aşamalarda)

1. Classical Knowledge-Based Agent
2. Random Rule Selection
3. Evolutionary Knowledge-Based Agent

Derin öğrenme veya standart makine öğrenmesi sınıflandırıcısı temel yöntem olarak kullanılmaz.

## Kalıcı kurallar

- Kodlar sade, modüler ve lisans öğrencilerinin anlayabileceği şekilde yazılır.
- Değişken ve fonksiyon isimleri İngilizce; kod yorumları ve Markdown açıklamaları Türkçe.
- Kodlar gerçekten çalıştırılır ve sonuçları doğrulanır.
- Uydurma veri, deney sonucu veya kaynak kullanılmaz.
- Veri sızıntısına izin verilmez (eğitim/test ayrımı yapıldıktan sonra test verisi yalnızca değerlendirmede kullanılır).
- Önemli parametreler kolayca değiştirilebilir şekilde düzenlenir.
- Mevcut aşamanın dışına çıkılmaz.
- Akademik rapor ve sunum hazırlanır.

## Veri seti bilgileri (Aşama 1'de doğrulandı)

- **Kaynak:** UCI Machine Learning Repository – Zoo Data Set
- **Bağlantı:** https://archive.ics.uci.edu/dataset/111/zoo
- **İndirme adresi:** https://archive.ics.uci.edu/static/public/111/zoo.zip
- **Ham dosyalar:** `data/raw/zoo.data`, `data/raw/zoo.names`, `data/raw/Index`, `data/raw/zoo.zip` (değiştirilmeden saklanır)
- **Boyut:** 101 satır × 18 sütun (animal_name + 15 ikili özellik + legs + class_type)
- **Sınıflar:** 1 mammal (41), 2 bird (20), 3 reptile (5), 4 fish (13), 5 amphibian (4), 6 insect (8), 7 invertebrate (10)
- **Eksik değer:** 0 | **Tam tekrarlanan satır:** 0
- **Sınıflandırma özellikleri:** **16** = 15 ikili özellik + 1 çok değerli (`legs`). (Aşama 1'deki "16 ikili" ifadesi hataydı; Aşama 2'de düzeltildi.)
- **Tanımlayıcı:** `sample_id` (`S001`–`S101`, Aşama 2'de atandı; sınıflandırma girdisi değil). `animal_name` yalnızca okunabilirlik için saklanır; kural koşullarında kullanılmaz (`frog` adı iki kez geçer; iki kayıt `venomous` değerinde farklıdır, ikisi de sınıf 5'tir)
- **Hedef değişken:** `class_type` (1–7)
- **`legs` değerleri:** {0, 2, 4, 5, 6, 8} | diğer 15 özellik ikili (0/1)
- **Benzersiz özellik vektörü:** 16 özelliğin tamamı (`legs` dahil) üzerinden **59** benzersiz vektör; 19 grup birden fazla kayıt paylaşır; **aynı vektörü paylaşan toplam 61 kayıt**; **tekrarlanan fazladan kayıt 42** (= 61 − 19 = 101 − 59). Çelişen etiket 0. (Karşılaştırma: legs hariç 15 özellik için 53 benzersiz, 67 paylaşılan, 48 fazladan. Aşama 1'de 59/42 yanlışlıkla 15 özellik için yazılmıştı.)

## Aşama 2 kararları (veri hazırlama)

- **sample_id:** Her kayda benzersiz `sample_id` (`S001`–`S101`) atandı. `sample_id` ve `animal_name` sınıflandırma girdisi değildir; `X` yalnızca 16 özellikten oluşur.
- **X / y:** `X` = 16 özellik (satır bazında orijinal değerler: ikili 0/1, `legs` olduğu gibi; normalizasyon/dönüşüm yok). `y` = `class_type`. Tüm veri için X (101, 16), y (101,).
- **Mantıksal gerçekler (yeni `animal_to_facts`):** Kayıt başına 21 gerçek + `sample_id` kullanılır. İkili özellikler: 1 → `has(sid, f)`, 0 → `not_has(sid, f)`. `legs`: `legs(sid, n)` + diğer 5 olası değer için `legs_not(sid, m)` (`LEGS_VALUES = [0,2,4,5,6,8]`). `legs = 0` bilinen değerdir ("bacağı yok"), bilinmeyen değil; eksik değer yoktur. Gerçeklerden kurulan vektör orijinalle birebir aynı (doğrulandı).
- **Ayrım yöntemi:** Grup tabanlı stratifiye ayrım. Grup = aynı 16 özellik vektörü (`vector_key` = özelliklerin `|` ile birleştirilmiş hâli). Bir grup tamamen eğitim veya tamamen test kümesine gider.
- **Random seed = 42** (`numpy.random.default_rng(42)`), hedef test oranı 0.20. Her sınıf için: gruplar rastgele sıraya konur, kayıt sayısına göre büyükten küçüğe sıralanır, `round(0.20 × sınıf kaydı)` hedefini aşmayacak şekilde sırayla test kümesine eklenir; kalanlar eğitim.
- **Eğitim:** 80 kayıt (%79,21), 51 vektör grubu. **Test:** 21 kayıt (%20,79), 8 vektör grubu. Sınıf dağılımı: eğitim {1:33, 2:16, 3:4, 4:10, 5:3, 6:6, 7:8}, test {1:8, 2:4, 3:1, 4:3, 5:1, 6:2, 7:2}. Her iki kümede 7 sınıf var.
- **Sızıntı kontrolleri:** sample_id / satır indeksi / vektör kesişimi 0; birebir aynı özellik satırı 0; birleşim 101; her iki kümede 7 sınıf — tümü geçti.
- **Kaydedilen dosyalar:** `data/processed/train.csv` (80×20) ve `data/processed/test.csv` (21×20). Sütunlar: `sample_id, animal_name, 16 özellik, class_type, vector_key`. `vector_key` türetilmiş yardımcı sütundur (sınıflandırma girdisi değil, grup/sızıntı takibi için).
- **Değişmez kural:** Genetik algoritmanın fitness değerlendirmesi, parametre seçimi ve kural seçimi **yalnızca eğitim verisi** (`train.csv`) üzerinde yapılır; `test.csv` yalnızca nihai değerlendirmede kullanılır.
- **Sabitler:** `RANDOM_SEED = 42`, `TEST_RATIO = 0.20`, `FEATURE_COLS` (16), `BINARY_COLS` (15), `LEGS_VALUES = [0, 2, 4, 5, 6, 8]`, `TARGET_COL = "class_type"`, `CLASS_NAMES`, `VECTOR_KEY_COL = "vector_key"`, `PROCESSED_DIR = data/processed`.

## Aşama durumu

- [x] Aşama 1: Veri seti ve proje altyapısı – tamamlandı (rapor: `STAGE_01_REPORT.md`; 16 özellik / benzersiz vektör düzeltmeleri `STAGE_02_REPORT.md`'de)
- [x] Aşama 2: Veri hazırlama ve eğitim-test ayrımı – tamamlandı (rapor: `STAGE_02_REPORT.md`)
- [ ] Aşama 3+: sınıflandırma kuralları, genetik algoritma, grafikler – talimat bekleniyor


## Teknik projenin tamamlanması (Aşama 3–10)
- Tek Notebook korunarak 60 hücreye (33 kod hücresi) genişletildi. Orijinal ham veri ve split CSV dosyaları byte düzeyinde değişmedi.
- Kısıtlı Horn kuralları; Rule, KnowledgeBasedAgent.tell/ask; açık yokluk, UNKNOWN, CONFLICT ve örnek bazlı gerçek izolasyonu.
- 8 manuel kural, yalnız eğitimde seçilmiş 54 ek aday; toplam 62 aday. TELL/ASK ve hızlı kural eşleşme matrisi eşitliği denetlendi.
- Fitness = doğruluk − 0.002×kural sayısı − 0.0005×atom sayısı − 0.10×conflict oranı.
- GA: 40 popülasyon, 35 nesil ve başlangıç popülasyonu, 0.04 mutasyon, 0.8 çaprazlama, 3 turnuva, elitizm. GA ve random 42–51 tohumları, her biri 1440 fitness değerlendirmesi.
- Mutasyon duyarlılık deneyi: 0, 0.04, 0.15 (5 tohum, sadece eğitim); nihai parametreler değiştirilmedi.
- Nihai test metrikleri optimizasyon ve tüm modeller kilitlendikten sonra hesaplandı.
- 33 kod hücresi IPython tek işlem içi ortamda hatasız yürütüldü; normal Jupyter kernel soketleri çalışma ortamında engellendi. Gerçek çıktı ve görseller Notebook içine gömüldü.
- 7 PNG; ayrıntılı CSV'ler, seçilmiş model maskeleri ve deney ortamı results/ altında.
- [x] Teknik aşamalar 3–10 tamamlandı. Akademik rapor ve beş dakikalık sunum ayrı hazırlanacaktır.
