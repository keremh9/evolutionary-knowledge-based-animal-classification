# EKBA – Evolutionary Knowledge-Based Animal Classification Agent

UCI **Zoo** veri setindeki hayvanları, elle yazılmış mantıksal **Horn kuralları** ve genetik algoritmayla seçilen aday kurallarla sınıflandıran açıklanabilir bir **bilgi tabanlı ajan** projesi. Üç yaklaşım aynı veri, aynı kural havuzu ve aynı değerlendirme protokolü altında karşılaştırılır:

1. **Manual (Classical Knowledge-Based Agent):** 8 elle yazılmış kural, optimizasyon yok.
2. **GA (Evolutionary Knowledge-Based Agent):** 62 bitlik kromozom üzerinde genetik algoritma ile kural seçimi.
3. **Random Rule Selection:** Aynı havuz, fitness ve bütçeyle evrimsel seçim olmadan rastgele arama (kontrol grubu).

> Temel sınıflandırıcı olarak derin öğrenme veya standart makine öğrenmesi kullanılmamıştır. Sistem, gerçekler üzerinden ileri zincirleme yapan sınırlı bir Horn-kural motorudur.

---

## Öne çıkan sonuçlar (bağımsız test, 21 örnek)

| Yöntem | Test Accuracy | Macro F1 | Aktif kural | Koşul atomu | Çelişki |
|---|---:|---:|---:|---:|---:|
| **Manual** | **%90,48** (19/21) | **0,8095** | 8,00 | 28,00 | 0,00 |
| Random | %85,71 (18/21) | 0,6524 | 10,30 | 26,40 | 0,00 |
| GA | %82,86 | 0,6415 | 9,20 | 22,80 | 0,30 |

- GA ve Random satırları **10 bağımsız tohumun (42–51) ortalamasıdır** (GA'da tohum başına doğru sayısı 16–18 arasında değişir; SD = 0,046); Manual tek deterministik modeldir.
- Eğitimde üç yöntem de **%100 doğruluk** elde etti. GA, ortalama eğitim fitness'ını rastgele aramaya göre yükseltti (0,9702 > 0,9662) ve klasik ajandan **daha az koşul atomu** kullanan (22,8'a karşı 28) modeller buldu; etkin kural sayısı ise klasikten fazlaydı (9,2'ye karşı 8). Bu, **test doğruluğunda iyileşme anlamına gelmedi**.
- Eğitim fitness'ına göre seçilen **temsili modeller**: Manual %90,48 (19/21, 8 kural, 28 atom) · GA (seed 51) %85,71 (18/21, 8 kural, 19 atom) · Random (seed 42) %85,71 (18/21, 10 kural, 24 atom).

---

## Veri seti

- **Kaynak:** [UCI Machine Learning Repository – Zoo Data Set](https://archive.ics.uci.edu/dataset/111/zoo)
- **Boyut:** 101 kayıt, 16 sınıflandırma özelliği (15 ikili + çok değerli `legs`), 7 sınıf: mammal (41), bird (20), reptile (5), fish (13), amphibian (4), insect (8), invertebrate (10).
- **Eksik değer:** 0 · **Tam tekrarlanan satır:** 0 · **Çelişen etiket:** 0.
- `animal_name` ve `sample_id` yalnızca tanımlayıcıdır; sınıflandırma girdisi değildir. Ajan, her kaydı `has/not_has` ve `legs/legs_not` gibi **21 mantıksal gerçeğe** dönüştürür. Özelliğin yokluğu (`not_has`) ile bilinmemesi farklıdır.
- **Ayrım:** Grup tabanlı stratifiye ayrım (`numpy.random.default_rng(42)`, hedef %20 test). Aynı 16 özellik vektörünü paylaşan kayıtlar aynı kümede kalır → **80 eğitim / 21 test** kayıt, **51 / 8** benzersiz vektör grubu. Test verisi yalnızca nihai değerlendirmede kullanılır.

![Sınıf dağılımı](results/figures/01_class_distribution.png)

---

## Yöntem

### 1. Klasik bilgi tabanlı ajan (TELL / ASK)
- **TELL:** Gerçekleri örnek kimliği (`sample_id`) altında bilgi tabanına ekler. Sınıf etiketi girdi değildir.
- **ASK:** Etkin tüm kuralların koşullarını kontrol eder, sınıfı ve tetiklenen kuralları gerekçe olarak döndürür.
- Her kural `koşullar ⇒ sonuç sınıfı` biçimindedir (ör. `has(x, milk) ⇒ class(x, mammal)`). Sonuçlar yeni kural koşulu olmadığından tek ileri zincirleme turu yeterlidir.
- **UNKNOWN:** hiçbir kural eşleşmez. **CONFLICT:** iki farklı sınıf çıkar (aynı sınıfı çıkaran iki kural çelişki sayılmaz). Her ikisi de yanlış tahmin olarak değerlendirilir.
- 8 manuel kural 7 sınıfın tamamını kapsar.

### 2. Aday kural havuzu
- 8 manuel kural + eğitim verisinden türetilen **54 aday** = **62 kural**.
- Adaylar en fazla 3 atomlu Horn kurallarıdır; en az iki farklı eğitim vektöründe eşleşmeli ve eşleşmelerin en az %85'i hedef sınıfa ait olmalıdır. Yalnızca eğitim kümesi kullanılır; test etiketleri aday üretiminde görülmez.
- Bu, kural yapısının genetik olarak üretilmesi değil, **önceden oluşturulmuş kural havuzundan genetik seçimdir**.

### 3. Genetik algoritma
- **Kromozom:** 62 bit (1 = kural etkin, 0 = pasif).
- **Fitness:** `accuracy − 0,002 × etkin_kural − 0,0005 × atom − 0,10 × çelişki_oranı` (yalnızca eğitim verisi).
- `RuleScorer` eşleşmeleri önceden hesaplayarak fitness'ı hızlandırır; tahminlerin doğrudan TELL/ASK ile birebir aynı olduğu doğrulanmıştır.
- **Parametreler:** popülasyon 40, nesil 35 (+ başlangıç), mutasyon 0,04, çaprazlama 0,8, turnuva seçimi 3, elitizm 1, tohumlar 42–51, toplam **1440 fitness değerlendirmesi**.
- Random Rule Selection aynı aday havuzu, aynı fitness, aynı başlangıç dağılımı (aktivasyon olasılığı 0,2) ve aynı 1440 değerlendirme bütçesini evrimsel seçim olmadan kullanır.

### 4. Duyarlılık deneyi (yalnızca eğitim, 5 tohum)

| Mutasyon oranı | Ortalama fitness | Standart sapma | Ortalama etkin kural |
|---:|---:|---:|---:|
| %0 | 0,9675 | 0,0034 | 9,80 |
| **%4 (seçilen)** | **0,9699** | 0,0022 | 9,40 |
| %15 | 0,9559 | 0,0054 | 13,20 |

Yüksek mutasyon oranı aramayı bozar; mutasyonun kapatılması da hafif düşüşe yol açar.

---

## Deney sonuçları

### Test performansı
![Test performansı](results/figures/02_test_performance.png)

- Test doğruluğu: Manual %90,48 > Random %85,71 > GA %82,86.
- GA'nın ortalama etkin kural sayısı (9,2) klasik ajanınkinden (8) **fazla**, buna karşın koşul atomu sayısı (22,8) klasik ajandan (28) **azdır**. Yani GA yalnızca koşul karmaşıklığında azalma sağlamıştır.
- GA ve Random'da en iyi sonuçlar mammal, bird, reptile, fish sınıflarında %100; hatalar ağırlıklı olarak `invertebrate` ve `amphibian` sınıflarında (testte 2 ve 1 örnek) toplanmaktadır.

### Sınıf bazlı metrikler (temsili modeller)

| Sınıf | Test desteği | Manual F1 | GA F1 | Random F1 |
|---|---:|---:|---:|---:|
| mammal | 8 | 1,000 | 1,000 | 1,000 |
| bird | 4 | 1,000 | 1,000 | 1,000 |
| reptile | 1 | 1,000 | 1,000 | 1,000 |
| fish | 3 | 1,000 | 1,000 | 1,000 |
| amphibian | 1 | 1,000 | 0,000 | 0,000 |
| insect | 2 | 0,667 | 0,667 | 0,667 |
| invertebrate | 2 | 0,000 | 0,000 | 0,000 |

![Karışıklık matrisleri](results/figures/04_confusion_matrices.png)

### Eğitim fitness yakınsaması
![Fitness yakınsaması](results/figures/03_fitness_convergence.png)

### Kural karmaşıklığı
![Kural karmaşıklığı](results/figures/05_rule_complexity.png)

### Mutasyon duyarlılığı
![Mutasyon duyarlılığı](results/figures/06_mutation_sensitivity.png)

### Hesaplama maliyeti

| Yöntem | Ortalama en iyi fitness | Standart sapma | Maksimum fitness | Ortalama arama süresi (sn) |
|---|---:|---:|---:|---:|
| Manual | 0,9700 | — | 0,9700 | 0 (optimizasyon yok) |
| Random | 0,9662 | 0,0021 | 0,9680 | 0,0999 |
| GA | **0,9702** | 0,0027 | **0,9745** | 0,1258 |

Ortak ön işlem (arama süresinden ayrı raporlanır): aday kural üretimi 0,1347 sn, eğitim eşleşme matrisi 0,0076 sn.

![Hesaplama maliyeti](results/figures/07_computational_cost.png)

---

## Sınırlılıklar

- Test kümesi 21 kayıt ve yalnızca **8 farklı özellik vektörü** içerir; her hata doğruluğu **4,76 yüzde puan** değiştirir. Sınıf başına örnek sayıları çok küçüktür (bazı sınıflarda 1). Bu nedenle genelleme iddiaları sınırlıdır.
- Standart sapma ve %95 t güven aralıkları 10 tohumun **aynı test kümesindeki** sonuçlarını özetler; yeni veri setlerine ilişkin güven aralığı değildir. Ham t aralıkları sayım/metrik sınırlarının dışına çıkabildiğinden grafiklerde SD gösterilmiştir.
- Aday kural keşfi basit, sınırlı Horn biçiminde ve veri setine özgü sezgiseldir; biyolojik taksonomiye evrensel tanı kuralı olarak uygulanamaz.
- Genetik algoritma **yeni özellikler öğrenmez**; aday mantıksal kuralların en uygun alt kümesini arar. Eğitimde yüksek fitness, testte yüksek doğruluk garantisi değildir.
- Test sonuçları görüldükten sonra kurallar ve parametreler değiştirilmemiştir. İkinci notebook yürütmesinde yalnızca grafik okunurluğu ve ortak ön işlem süre ölçümü eklenmiş, kilitli modeller (`locked_models.json`) byte düzeyinde aynı kalmıştır.

---

## Proje yapısı

```
EKBA_Animal_Classification/
├── EKBA_Animal_Classification.ipynb   # Ana notebook (60 hücre, 33 kod hücresi; çıktılar ve 7 grafik gömülü)
├── execute_notebook.py                # Notebook'u tek süreçte hatasız çalıştırıp çıktıları kaydeden betik
├── requirements.txt                   # Sabitlenmiş Python bağımlılıkları (Python 3.12)
├── README.md                          # Bu dosya
├── PROJECT_CONTEXT.md                 # Proje bağlamı ve kalıcı kurallar
├── STAGE_01_REPORT.md                 # Aşama 1 raporu (veri keşfi)
├── STAGE_02_REPORT.md                 # Aşama 2 raporu (veri hazırlama ve ayrım)
├── TECHNICAL_RESULTS.md               # Teknik sonuç raporu
├── KOD_ANLATIM_NOTLARI.md             # Kod sunum rehberi
├── data/
│   ├── raw/                           # Orijinal UCI dosyaları (zoo.data, zoo.names, Index, zoo.zip)
│   └── processed/                     # train.csv (80), test.csv (21)
└── results/
    ├── figures/                       # 7 yüksek çözünürlüklü PNG grafik
    └── tables/                        # 12 CSV/JSON kontrol ve sonuç dosyası
```

### Notebook içeriği
| Bölüm | İçerik |
|---|---|
| Aşama 1–2 | Veri keşfi, mantıksal gerçekler, özellik vektörleri, grup tabanlı 80/21 ayrım, sızıntı kontrolleri |
| Bölüm 3 | `Rule`, `KnowledgeBasedAgent`, TELL/ASK, UNKNOWN/CONFLICT, 8 manuel kural |
| Bölüm 4 | Aday kural havuzu, `RuleScorer`, ikili kromozom, `genetic_search`, `random_search`, eğitim deneyleri, mutasyon duyarlılığı |
| Bölüm 5 | Kilitli modellerin bağımsız testi, metrikler, karışıklık matrisleri, 7 grafik |
| Bölüm 6 | Sınırlılıklar ve görev dağılımı |

---

## Çalıştırma

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# Seçenek 1: Jupyter ile açıp hücreleri sırayla çalıştırın
jupyter notebook EKBA_Animal_Classification.ipynb

# Seçenek 2: Çıktıları yeniden üretip notebook'a kaydetmek için
python execute_notebook.py EKBA_Animal_Classification.ipynb
```

Not: Bazı kısıtlı ortamlarda Jupyter TCP soketi açılamadığı için `execute_notebook.py` notebook'u tek işlem içi IPython kabuğunda çalıştırır.
