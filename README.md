# EKBA – Evolutionary Knowledge-Based Animal Classification Agent

Hayvanların özelliklerinden mantıksal çıkarım yapan bilgi tabanlı bir sınıflandırma ajanı geliştirmeyi
amaçlayan bir dönem projesi. Ajanın kural tabanı, aday kuralların en uygun kombinasyonunu seçen bir
genetik algoritma ile aranır.

Proje şu anda **Aşama 1 (veri seti ve proje altyapısı)** ve **Aşama 2 (veri hazırlama ve eğitim-test
ayrımı)** aşamalarını tamamlamış durumdadır. Sınıflandırma kuralları, bilgi tabanlı ajan, genetik
algoritma, fitness fonksiyonu, deney sonuçları ve grafikler henüz oluşturulmamıştır; bu bölümler ilerleyen
aşamalarda eklenecektir. Bu README'de yalnızca mevcut ve doğrulanmış çalışma yer almaktadır.

## İçindekiler

1. [Projenin Amacı](#projenin-amacı)
2. [Veri Seti](#veri-seti)
3. [Veri Hazırlama](#veri-hazırlama)
4. [Ajan Mimarisi (Planlanan)](#ajan-mimarisi-planlanan)
5. [Genetik Algoritma (Planlanan)](#genetik-algoritma-planlanan)
6. [Fitness Fonksiyonu (Planlanan)](#fitness-fonksiyonu-planlanan)
7. [Deney Sonuçları ve Grafikler](#deney-sonuçları-ve-grafikler)
8. [Klasör Yapısı](#klasör-yapısı)
9. [Kullanılan Teknolojiler](#kullanılan-teknolojiler)
10. [Çalıştırma Adımları](#çalıştırma-adımları)
11. [Proje Durumu](#proje-durumu)

## Projenin Amacı

- Hayvan kayıtlarını, her biri bir gerçekler kümesi olarak temsil edilen özelliklerden mantıksal çıkarımla
  sınıflandıran klasik bir bilgi tabanlı ajan geliştirmek.
- Aday sınıflandırma kurallarının en uygun kombinasyonunu genetik algoritma ile belirlemek.
- İlerleyen aşamalarda üç yöntemi karşılaştırmak:
  1. Klasik bilgi tabanlı ajan (Classical Knowledge-Based Agent)
  2. Rastgele kural seçimi (Random Rule Selection)
  3. Evrimsel bilgi tabanlı ajan (Evolutionary Knowledge-Based Agent)

Derin öğrenme veya standart makine öğrenmesi sınıflandırıcıları temel yöntem olarak kullanılmaz.
Proje, ders kapsamında dört kişilik bir ekip tarafından yürütülmektedir.

## Veri Seti

**Kaynak:** UCI Machine Learning Repository – Zoo Data Set (ID: 111)
(<https://archive.ics.uci.edu/dataset/111/zoo>). Veri seti Richard Forsyth tarafından 1990 yılında
oluşturulmuştur.

Ham dosyalar `data/raw/` klasöründe değiştirilmeden saklanır:

| Dosya | İçerik |
|-------|--------|
| `zoo.data` | Ham veri (101 satır, başlık satırı yok) |
| `zoo.names` | Özellik açıklamaları |
| `Index` | Arşiv dizin dosyası |
| `zoo.zip` | UCI'dan indirilen orijinal arşiv |

### Genel yapı

- 101 kayıt, 18 sütun: 1 tanımlayıcı (`animal_name`), 16 sınıflandırma özelliği, 1 hedef (`class_type`).
- Eksik değer sayısı: 0. Tüm sütunlara göre birebir tekrarlanan satır sayısı: 0.
- `frog` adı iki kez geçer; bu iki kayıt `venomous` özelliğinde farklıdır ve ikisi de 5. sınıfa aittir.

### Sınıflar

| class_type | Sınıf | Kayıt | Oran |
|-----------:|-------|------:|-----:|
| 1 | mammal (memeli) | 41 | %40,59 |
| 2 | bird (kuş) | 20 | %19,80 |
| 3 | reptile (sürüngen) | 5 | %4,95 |
| 4 | fish (balık) | 13 | %12,87 |
| 5 | amphibian (amfibi) | 4 | %3,96 |
| 6 | insect (böcek) | 8 | %7,92 |
| 7 | invertebrate (omurgasız) | 10 | %9,90 |
| | **Toplam** | **101** | **%100** |

Sınıf dağılımı dengesizdir: en kalabalık sınıf (mammal, 41 kayıt) en küçük sınıfın (amphibian, 4 kayıt)
10,25 katıdır. Bu nedenle değerlendirmede sınıf bazlı sonuçların (precision, recall, karmaşıklık matrisi)
raporlanması hedeflenmektedir.

### Sınıflandırma özellikleri

`hair, feathers, eggs, milk, airborne, aquatic, predator, toothed, backbone, breathes, venomous, fins,
legs, tail, domestic, catsize`

- 15 özellik ikili (0/1) değer alır.
- `legs` çok değerlidir: {0, 2, 4, 5, 6, 8}. Dağılım: 0 → 23, 2 → 27, 4 → 38, 5 → 1, 6 → 10, 8 → 2.
- `animal_name` yalnızca okunabilirlik için tutulur; kural koşullarında ve sınıflandırma girdisinde
  kullanılmaz. `legs = 0` "bacağı yok" anlamına gelen bilinen bir değerdir.

### Mantıksal gerçekler

Her kayıt, `sample_id` (`S001`–`S101`) ile tanımlanan 21 mantıksal gerçeğe dönüştürülür:

- İkili özellikler: değer 1 → `has(sample_id, özellik)`, değer 0 → `not_has(sample_id, özellik)` (15 gerçek)
- `legs`: `legs(sample_id, n)` ve diğer beş olası değer için `legs_not(sample_id, m)` (6 gerçek)

Örnek (`S001`, aardvark):

```text
has(S001, hair), not_has(S001, feathers), not_has(S001, eggs), has(S001, milk),
not_has(S001, airborne), not_has(S001, aquatic), has(S001, predator), has(S001, toothed),
has(S001, backbone), has(S001, breathes), not_has(S001, venomous), not_has(S001, fins),
not_has(S001, tail), not_has(S001, domestic), has(S001, catsize),
legs(S001, 4), legs_not(S001, 0), legs_not(S001, 2), legs_not(S001, 5),
legs_not(S001, 6), legs_not(S001, 8)
```

Gerçeklerden yeniden kurulan 16 özellikli vektörün orijinal veriyle birebir aynı olduğu doğrulanmıştır.

## Veri Hazırlama

### Özellik matrisi

- `X`: 101 × 16 (15 ikili özellik + `legs`), değerler orijinal hâliyle; normalizasyon uygulanmaz.
- `y`: `class_type` (1–7), 101 kayıt.
- `sample_id` ve `animal_name` `X` içinde yer almaz.

### Benzersiz özellik vektörleri

16 özelliğin tamamı üzerinden:

| Ölçüt | Değer |
|-------|------:|
| Toplam kayıt | 101 |
| Benzersiz vektör | 59 |
| Birden fazla kaydın paylaştığı grup | 19 |
| Aynı vektörü paylaşan toplam kayıt | 61 |
| Tekrarlanan fazladan kayıt | 42 |
| Farklı sınıfa ait çelişen vektör | 0 |

Aynı vektörü paylaşan tüm kayıtlar aynı sınıfa aittir.

### Eğitim-test ayrımı

Ayrım **grup tabanlı stratifiye** yöntemle yapılır: aynı 16 özellik vektörünü paylaşan kayıtlar tek bir
grup kabul edilir ve grup bütünüyle eğitim ya da test kümesine gider. Böylece aynı vektörün her iki kümede
bulunması engellenir. Random seed = 42, hedef test oranı = 0.20'dir.

| class_type | Sınıf | Eğitim | Test | Toplam |
|-----------:|-------|-------:|-----:|-------:|
| 1 | mammal | 33 | 8 | 41 |
| 2 | bird | 16 | 4 | 20 |
| 3 | reptile | 4 | 1 | 5 |
| 4 | fish | 10 | 3 | 13 |
| 5 | amphibian | 3 | 1 | 4 |
| 6 | insect | 6 | 2 | 8 |
| 7 | invertebrate | 8 | 2 | 10 |
| | **Toplam** | **80** | **21** | **101** |

- Eğitim: 80 kayıt (%79,21), 51 vektör grubu
- Test: 21 kayıt (%20,79), 8 vektör grubu
- Her iki kümede yedi sınıfın tamamı temsil edilmektedir.

Ayrım sonrası yapılan sızıntı kontrollerinin tamamı geçmiştir: `sample_id`, satır indeksi ve özellik
vektörü kesişimleri 0; eğitim ve test kümelerinde birebir aynı özellik satırı 0; iki kümenin toplamı 101.

**Temel kural:** Genetik algoritmanın fitness değerlendirmesi, parametre seçimi ve kural seçimi yalnızca
`data/processed/train.csv` üzerinde yapılır. `test.csv` yalnızca nihai değerlendirmede kullanılır.

İşlenmiş dosyalar `data/processed/` klasöründedir: `train.csv` (80 × 20) ve `test.csv` (21 × 20).
Sütunlar: `sample_id, animal_name`, 16 özellik, `class_type`, `vector_key`.
`vector_key`, 16 özellikten türetilmiş yardımcı bir sütundur; sınıflandırma girdisi değildir, yalnızca
grup takibi ve sızıntı kontrolü için kullanılır.

## Ajan Mimarisi (Planlanan)

Bu bölüm henüz uygulanmamıştır. Mevcut aşamalarda yalnızca ajanın üzerinde çalışacağı gerçekler kümesi
(`has`, `not_has`, `legs`, `legs_not`) tanımlanmıştır:

- **Bilgi tabanı:** `sample_id` bazında tutulan mantıksal gerçekler.
- **Aday kurallar:** `EĞER koşul(lar) İSE sınıf` biçiminde kurallar; koşullar gerçekler üzerinden
  (ör. `has(X, milk)`, `legs(X, 0)`) ifade edilir.
- **Çıkarım:** Bir kaydın gerçekleriyle eşleşen kuralların ateşlenmesi ve sınıf kararının belirlenmesi.
- `legs_not` gerçekleri `legs(X, n)` bilgisinden türetilebildiği için aday kural üretiminde `legs`
  eşitlik kalıbıyla ele alınacaktır.

## Genetik Algoritma (Planlanan)

Bu bölüm henüz uygulanmamıştır. Hedeflenen yaklaşım, kural kümesini bir birey olarak temsil edip kural
kombinasyonlarını evrimsel arama ile iyileştirmektir. Parametre seçimi ve değerlendirme yalnızca eğitim
verisi üzerinde yapılacaktır.

## Fitness Fonksiyonu (Planlanan)

Bu bölüm henüz uygulanmamıştır. Fitness fonksiyonu da yalnızca `train.csv` üzerinden hesaplanacak;
test kümesi optimizasyon sürecine dâhil edilmeyecektir.

## Deney Sonuçları ve Grafikler

Projede henüz sınıflandırma deneyi çalıştırılmamış ve grafik üretilmemiştir; bu nedenle bu bölümde raporlanan
bir doğruluk, fitness ya da karşılaştırma sonucu bulunmamaktadır. Grafikler ve deney sonuçları, ilgili
aşamalar tamamlandığında bu bölüme eklenecektir.

Mevcut aşamalarda doğrulanan çıktılar şunlardır:

- Notebook 22 kod hücresiyle baştan sona hatasız çalıştırılmıştır.
- Veri seti: 101 × 18; eksik değer 0; tekrarlanan satır 0; ikili özelliklerin tümü 0/1.
- `legs` değerleri {0, 2, 4, 5, 6, 8}; `class_type` değerleri 1–7.
- 59 benzersiz vektör; 11 sızıntı kontrolünün tamamı geçmiş; `train.csv` ve `test.csv` orijinal veriyle
  tutarlıdır.

## Klasör Yapısı

```text
evolutionary-knowledge-based-animal-classification/
├── EKBA_Animal_Classification.ipynb   # Ana notebook (Aşama 1 ve Aşama 2, çalıştırılmış)
├── PROJECT_CONTEXT.md                 # Proje bağlamı, kararlar ve kalıcı kurallar
├── STAGE_01_REPORT.md                 # Aşama 1 teknik raporu
├── STAGE_02_REPORT.md                 # Aşama 2 teknik raporu
├── README.md
├── requirements.txt
├── .gitignore
└── data/
    ├── raw/
    │   ├── zoo.data                   # Ham veri
    │   ├── zoo.names                  # Özellik açıklamaları
    │   ├── Index                      # Arşiv dizini
    │   └── zoo.zip                    # Orijinal UCI arşivi
    └── processed/
        ├── train.csv                  # Eğitim kümesi (80 × 20)
        └── test.csv                   # Test kümesi (21 × 20)
```

## Kullanılan Teknolojiler

- Python 3.12.5
- Jupyter Notebook
- pandas 2.3.3
- NumPy 1.26.4
- nbformat 5.10.4 (notebook içinde kütüphane sürümlerini yazdırmak için)
- nbclient 0.10.2, nbconvert 7.16.6, ipykernel 7.1.0 (notebook'u komut satırından çalıştırmak için)

## Çalıştırma Adımları

1. Depoyu klonlayın ve proje klasörüne girin:

   ```bash
   git clone <depo-adresi>
   cd evolutionary-knowledge-based-animal-classification
   ```

2. (İsteğe bağlı) Sanal ortam oluşturup bağımlılıkları yükleyin:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   # source .venv/bin/activate   # Linux / macOS
   pip install -r requirements.txt
   ```

3. Jupyter Notebook'u açın ve `EKBA_Animal_Classification.ipynb` dosyasını baştan sona çalıştırın:

   ```bash
   jupyter notebook EKBA_Animal_Classification.ipynb
   ```

   veya komut satırından:

   ```bash
   jupyter nbconvert --to notebook --execute --inplace EKBA_Animal_Classification.ipynb
   ```

Notebook, göreli `data/raw` ve `data/processed` yollarını kullanır; bu nedenle proje klasöründen
çalıştırılmalıdır.

## Proje Durumu

| Aşama | İçerik | Durum |
|-------|--------|-------|
| 1 | Veri seti ve proje altyapısı | Tamamlandı |
| 2 | Veri hazırlama ve eğitim-test ayrımı | Tamamlandı |
| 3+ | Sınıflandırma kuralları, ajan, genetik algoritma, fitness, deneyler ve grafikler | Planlandı |
