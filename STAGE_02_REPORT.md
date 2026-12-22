# EKBA – Aşama 2 Teknik Raporu: Veri Hazırlama ve Eğitim-Test Ayrımı

Tarih: 22 Aralık 2026 · Durum: Tamamlandı

Bu aşamada mevcut `EKBA_Animal_Classification.ipynb` notebook'una Aşama 2 hücreleri eklendi (10. bölümden
itibaren), Aşama 1'deki hatalı istatistikler ve gerçek dönüşümü düzeltildi. Sınıflandırma kuralı, genetik
algoritma veya grafik oluşturulmadı.

## 1. Düzeltilen Aşama 1 hataları

| # | Aşama 1'deki hata | Düzeltme |
|---|-------------------|----------|
| 1 | "16 ikili özellik; `legs` hariç" ifadesi (`STAGE_01_REPORT.md` §3 ve §10) | Veri setinde **15 ikili özellik + 1 çok değerli (`legs`) = 16 sınıflandırma özelliği** vardır. `zoo.names` de 15 Boolean + 2 numeric (legs, type) verir. Notebook hücre 13, 14, 19, 23 ve 20 özet sayfası düzeltildi. |
| 2 | "15 özellik vektörüne göre 59 benzersiz vektör, 42 satır aynı vektörü paylaşır" (§5, §10) ve "42 satır tekrarlanan" yorumu | Bu sayılar `legs` **dahil 16 özellik** için geçerlidir. `legs` hariç 15 özellik için doğru sayılar: 53 benzersiz vektör, 67 paylaşılan kayıt, 48 fazladan kayıt. Notebook'ta her iki hesap da açıkça 16 özellik hesabı olarak yeniden yapıldı; 15 özellikli hesap yalnızca karşılaştırma amacıyla gösterildi. |
| 3 | "Aynı vektörü paylaşan kayıt sayısı" ile "tekrarlanan fazladan kayıt sayısı" karıştırılmıştı | İki kavram ayrı hesaplandı (bkz. §2): paylaşılan kayıt 61, fazladan tekrar 42. |
| 4 | Kayıt tanımlayıcısı `animal_name` idi | Her kayda benzersiz `sample_id` (`S001`–`S101`) atandı; `animal_to_facts` artık `sample_id` kullanır. `animal_name` ve `sample_id` sınıflandırma girdisi değildir (`X` içinde yok). `animal_name` yalnızca CSV'lerde okunabilirlik için tutuldu. |
| 5 | `animal_to_facts` yalnızca 1 olan ikili özellikleri yazıyordu (0 = yokluk bilgisi kayboluyordu) | Yeni sürüm 1 → `has(sid, f)`, 0 → `not_has(sid, f)`; `legs` için `legs(sid, n)` + diğer değerler için `legs_not(sid, m)` yazar. |

Not: Aşama 1 raporu tarihsel kayıt olarak değiştirilmeden bırakıldı; doğru değerler bu raporda ve
`PROJECT_CONTEXT.md`'de yer alır.

## 2. Benzersiz özellik vektörleri ve tekrar istatistikleri

Hesap 16 özelliğin tamamı (`hair … fins, legs, tail, domestic, catsize`) üzerinden yapıldı.

| Ölçüt | 16 özellik (legs dahil) – **esas** | 15 özellik (legs hariç) – karşılaştırma |
|-------|-------------------------------------|-----------------------------------------|
| Toplam kayıt | 101 | 101 |
| Benzersiz vektör | **59** | 53 |
| Birden fazla kaydın paylaştığı grup | 19 | — |
| Aynı vektörü paylaşan toplam kayıt | **61** | 67 |
| Tekrarlanan fazladan kayıt (`grup − 1` toplamı) | **42** (= 61 − 19 = 101 − 59) | 48 |
| Farklı sınıfa ait çelişen vektör | 0 | 0 |

Sınıf bazında (16 özellik):

| Sınıf | Kayıt | Benzersiz vektör | Paylaşılan gruplardaki kayıt | En büyük grup |
|-------|------:|-----------------:|-----------------------------:|--------------:|
| mammal | 41 | 19 | 30 | 10 |
| bird | 20 | 12 | 12 | 4 |
| reptile | 5 | 5 | 0 | 1 |
| fish | 13 | 5 | 11 | 5 |
| amphibian | 4 | 4 | 0 | 1 |
| insect | 8 | 6 | 4 | 2 |
| invertebrate | 10 | 8 | 4 | 2 |

Aynı vektörü paylaşan tüm kayıtlar aynı sınıfa aittir; bu nedenle grup = sınıf içi tekrarlı örneklerden oluşur.
Bazı gruplar büyüktür (mammal'da 10 kayıtlık bir grup); grup bütünlüğü korunduğu için bu grup tek kümeye gider.

## 3. X ve y boyutları

- Özellik listesi `FEATURE_COLS` (16 sütun): `hair, feathers, eggs, milk, airborne, aquatic, predator, toothed,
  backbone, breathes, venomous, fins, legs, tail, domestic, catsize`
- İkili özellikler `BINARY_COLS` (15 sütun): yukarıdaki listeden `legs` hariç.
- **X: (101, 16)** – hepsi `int64`, değerler orijinal (ikili 0/1, `legs` ∈ {0, 2, 4, 5, 6, 8}); normalizasyon yok.
- **y: (101,)** – `class_type`, 1–7.
- `X_train`: (80, 16) · `y_train`: (80,) · `X_test`: (21, 16) · `y_test`: (21,)
- `sample_id` benzersiz: `True` (`S001` … `S101`). `X` içinde `animal_name` veya `sample_id` yok: `False`.

## 4. Eğitim ve test örnek sayıları

- **Eğitim:** 80 kayıt (%79,21) – 51 vektör grubu
- **Test:** 21 kayıt (%20,79) – 8 vektör grubu

## 5. Sınıf dağılımı

| class_type | Sınıf | Eğitim | Test | Toplam | Eğitim % | Test % |
|-----------:|-------|-------:|-----:|-------:|---------:|-------:|
| 1 | mammal | 33 | 8 | 41 | 80,49 | 19,51 |
| 2 | bird | 16 | 4 | 20 | 80,00 | 20,00 |
| 3 | reptile | 4 | 1 | 5 | 80,00 | 20,00 |
| 4 | fish | 10 | 3 | 13 | 76,92 | 23,08 |
| 5 | amphibian | 3 | 1 | 4 | 75,00 | 25,00 |
| 6 | insect | 6 | 2 | 8 | 75,00 | 25,00 |
| 7 | invertebrate | 8 | 2 | 10 | 80,00 | 20,00 |
| | **Toplam** | **80** | **21** | **101** | **79,21** | **20,79** |

Her iki kümede yedi sınıfın tamamı temsil edilmektedir.

## 6. Veri ayrımı yöntemi ve random seed

**Yöntem: grup tabanlı stratifiye ayrım (16 özellik vektörü = grup), random seed = 42, hedef test oranı = 0.20.**

1. Her 16 özellik vektörü (`vector_key`) bir grup kabul edilir; grubun sınıfı ve kayıt sayısı bulunur.
2. Her sınıf için ayrı olarak `numpy.random.default_rng(42)` ile gruplara rastgele bir sıra numarası atanır
   (grupları tarafsız karıştırmak için), ardından kayıt sayısına göre büyükten küçüğe sıralanır.
3. Sınıfın test hedefi `round(0.20 × sınıf kayıt sayısı)`'dır. Sırayla gruplar eklenir; hedefi aşmayacak şekilde
   eklenebilenler test, kalanlar eğitim kümesine gider. Bu açgözlü yaklaşım hedefe en yakın toplamı bulur ve
   her sınıfta en az bir grup eğitimde kalır (tüm grupları 1 kayıtlık olan reptile ve amphibian'da test için tam 1
   kayıt seçilir).
4. Kayıtlar `vector_key` üzerinden kümeye atanır.

Test kümesindeki kayıtlar (sample_id – ad – sınıf):
`S002 antelope (1), S006 buffalo (1), S016 crayfish (7), S018 deer (1), S023 elephant (1), S028 fruitbat (1),
S029 giraffe (1), S035 haddock (4), S041 housefly (6), S044 lark (2), S047 lobster (7), S052 moth (6),
S053 newt (5), S056 oryx (1), S060 pheasant (2), S063 pitviper (3), S074 seahorse (4), S083 sole (4),
S084 sparrow (2), S094 vampire (1), S101 wren (2)`

## 7. Veri sızıntısı kontrol sonuçları

Tüm kontroller geçti (`True`):

| Kontrol | Sonuç |
|---------|------:|
| `sample_id` kesişimi (0 olmalı) | 0 |
| Satır indeksi kesişimi (0 olmalı) | 0 |
| Özellik vektörü (`vector_key`) kesişimi (0 olmalı) | 0 |
| Birebir aynı özellik satırı (eğitim ∩ test) (0 olmalı) | 0 |
| Eğitimde geçen test vektörü sayısı (0 olmalı) | 0 |
| Testte geçen eğitim vektörü sayısı (0 olmalı) | 0 |
| Eğitim + test kayıt toplamı (101 olmalı) | 101 |
| Birleşimdeki benzersiz `sample_id` (101 olmalı) | 101 |
| Eğitimdeki sınıf sayısı (7 olmalı) | 7 |
| Testteki sınıf sayısı (7 olmalı) | 7 |
| Test kaydının hayvan adı, eğitimde aynı vektörle geçiyor mu (0 olmalı) | 0 |

Kaydedilen CSV dosyaları geri okunduğunda da kesişimler 0 ve eksik değer 0 bulundu.

## 8. Güncellenmiş `animal_to_facts` fonksiyonunun tam kodu

```python
LEGS_VALUES = sorted(int(v) for v in df["legs"].unique())   # [0, 2, 4, 5, 6, 8]

def animal_to_facts(row):
    """Bir hayvan kaydını mantıksal gerçekler listesine dönüştürür.
    Kaydı tanımlamak için sample_id kullanır; her özelliğin varlığını ve yokluğunu açıkça yazar."""
    sid = row["sample_id"]
    facts = []
    # İkili özellikler: 1 -> has, 0 -> not_has
    for col in BINARY_COLS:
        value = int(row[col])
        if value == 1:
            facts.append(f"has({sid}, {col})")
        else:
            facts.append(f"not_has({sid}, {col})")
    # legs: tek değer legs(sid, n), diğer olası değerlerin yokluğu legs_not(sid, m)
    legs_value = int(row["legs"])
    facts.append(f"legs({sid}, {legs_value})")
    for other in LEGS_VALUES:
        if other != legs_value:
            facts.append(f"legs_not({sid}, {other})")
    return facts
```

- Her kayıt için 21 gerçek: 15 ikili (`has`/`not_has`) + 1 `legs(sid, n)` + 5 `legs_not(sid, m)`.
- `legs = 0` bilinen değerdir ("bacağı yok"); veri setinde eksik değer yoktur, bilinmeyen değer yoktur. Örnek:
  `S003 bass` → `legs(S003, 0)`, `legs_not(S003, 2)`, `legs_not(S003, 4)`, `legs_not(S003, 5)`, `legs_not(S003, 6)`,
  `legs_not(S003, 8)`.
- `S001 aardvark` için çıktı: `has(S001, hair)`, `not_has(S001, feathers)`, `not_has(S001, eggs)`,
  `has(S001, milk)`, `not_has(S001, airborne)`, `not_has(S001, aquatic)`, `has(S001, predator)`,
  `has(S001, toothed)`, `has(S001, backbone)`, `has(S001, breathes)`, `not_has(S001, venomous)`,
  `not_has(S001, fins)`, `not_has(S001, tail)`, `not_has(S001, domestic)`, `has(S001, catsize)`,
  `legs(S001, 4)`, `legs_not(S001, 0)`, `legs_not(S001, 2)`, `legs_not(S001, 5)`, `legs_not(S001, 6)`,
  `legs_not(S001, 8)`.
- Doğrulama: gerçeklerden yeniden kurulan 16 özellik matrisi orijinalle birebir aynı (`True`); her kayıtta
  her ikili özellik için tam bir `has`/`not_has` çifti var (`True`); gerçeklerde `animal_name` geçmiyor (`False`).
- Not: `legs` için "değer yokluğu" aynı zamanda "diğer değerin varlığı"dır (closed-world varsayımı). Kural motoru
  yalnızca yokluğu görmek isterse `legs_not(sid, m)` gerçeği doğrudan `legs ≠ m` anlamına gelir; bu, "bacağı yok"
  bilgisiyle karıştırılmaz çünkü "bacağı yok" `legs(sid, 0)` gerçeğiyle temsil edilir.

## 9. Veri ayrımında kullanılan temel kod

```python
RANDOM_SEED = 42
TEST_RATIO = 0.20

# 16 özellik vektörü = grup
VECTOR_KEY_COL = "vector_key"
df[VECTOR_KEY_COL] = df[FEATURE_COLS].astype(str).agg("|".join, axis=1)
vector_table = (df.groupby(VECTOR_KEY_COL)
                  .agg(class_type=("class_type", "first"),
                       n_classes=("class_type", "nunique"),
                       n_records=("sample_id", "size"))
                  .reset_index())

rng = np.random.default_rng(RANDOM_SEED)
train_vector_keys, test_vector_keys = [], []

for cls in sorted(vector_table["class_type"].unique()):
    cls_groups = vector_table[vector_table["class_type"] == cls].copy()
    cls_groups["random_order"] = rng.random(len(cls_groups))          # tarafsız karıştırma
    cls_groups = cls_groups.sort_values("random_order")
    cls_groups = cls_groups.sort_values("n_records", ascending=False, kind="stable")  # büyük gruplar önce

    target_test = int(round(TEST_RATIO * cls_groups["n_records"].sum()))
    selected_test = 0
    for _, group in cls_groups.iterrows():
        if selected_test + group["n_records"] <= target_test:
            test_vector_keys.append(group[VECTOR_KEY_COL])
            selected_test += int(group["n_records"])
        else:
            train_vector_keys.append(group[VECTOR_KEY_COL])

# satır bazında kümeler
df["split"] = np.where(df[VECTOR_KEY_COL].isin(test_vector_keys), "test",
                np.where(df[VECTOR_KEY_COL].isin(train_vector_keys), "train", "unassigned"))
assert (df["split"] != "unassigned").all()
train_df = df[df["split"] == "train"].copy()
test_df = df[df["split"] == "test"].copy()
```

Kaydetme:

```python
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
SAVE_COLS = ["sample_id", "animal_name"] + FEATURE_COLS + [TARGET_COL, VECTOR_KEY_COL]
train_df[SAVE_COLS].to_csv(PROCESSED_DIR / "train.csv", index=False)
test_df[SAVE_COLS].to_csv(PROCESSED_DIR / "test.csv", index=False)
```

## 10. Oluşturulan dosyalar ve çalıştırma sonuçları

```
EKBA_Animal_Classification/
├── EKBA_Animal_Classification.ipynb   # 24 → 41 hücre (22 kod hücresi), baştan sona çalıştırıldı, 0 hata
├── PROJECT_CONTEXT.md                 # Aşama 2 kararları eklendi
├── STAGE_01_REPORT.md                 # değiştirilmedi (tarihsel kayıt)
├── STAGE_02_REPORT.md                 # bu rapor
└── data/
    ├── raw/                           # değiştirilmedi (SHA-256 aynı)
    └── processed/
        ├── train.csv                  # 80 satır × 20 sütun, 6.459 bayt
        └── test.csv                   # 21 satır × 20 sütun, 1.829 bayt
```

CSV sütunları (20): `sample_id, animal_name, hair, feathers, eggs, milk, airborne, aquatic, predator, toothed,
backbone, breathes, venomous, fins, legs, tail, domestic, catsize, class_type, vector_key`
(`vector_key` 16 özellikten türetilmiş yardımcı sütundur; sınıflandırma girdisi değildir, sızıntı kontrolü ve
grup takibi içindir. `animal_name` de sınıflandırma girdisi değildir.)

Çalıştırma: `python -m jupyter nbconvert --to notebook --execute --inplace EKBA_Animal_Classification.ipynb`
→ 22 kod hücresi, 0 hata (yalnızca `zmq` Proactor event loop `RuntimeWarning`'i, sorun değil).

Doğrulanan çıktılar: X (101, 16), y (101,); benzersiz vektör 59, paylaşılan kayıt 61, fazladan tekrar 42,
çelişen etiket 0; eğitim 80 (%79,21) / test 21 (%20,79); sınıf dağılımı §5'teki gibi; 11 sızıntı kontrolü `True`;
CSV geri okuma: (80, 20) ve (21, 20), orijinalle aynı (`True`), eksik değer 0, dosyalar arası kesişim 0.

## 11. Sorunlar ve sınırlılıklar

- **Sınıf dengesizliği ve küçük sınıflar:** reptile (5) ve amphibian (4) sınıflarında test kümesinde yalnızca
  1'er kayıt vardır; bu sınıflarda test metrikleri (özellikle recall) yüksek varyanslı olacaktır. Bu, veri
  setinin boyutunun doğal sonucudur.
- **Grup bütünlüğü nedeniyle sınıf içi oranlar tam %20 değildir:** özellikle fish %23,08, amphibian ve insect
  %25,00; tek kümeye gitmek zorunda olan büyük vektör grupları (ör. 10 kayıtlık grup) nedeniyle hedefe tam
  ulaşılamamıştır. Tüm sınıflarda %75–80 eğitim / %20–25 test aralığındadır.
- **Sınıf içi tekrar yapısı:** aynı vektörü paylaşan 61 kayıt (19 grup) yalnızca tek kümeye gider. Bu, test
  kümesinde bazı vektörlerin eğitimde "benzeri" olmaması anlamına gelir; kural tabanlı ajan için gerçekçi bir
  genelleme testidir ancak sınıf içi "yeni kombinasyon" sayısı küçüktür (test: 8 grup, 21 kayıt).
- **`legs_not` gerçeklerinin sayısı:** her kayıt için 5 adet `legs_not` gerçeği üretilir; bu gerçekler bilgi
  olarak `legs(sid, n)`'den türetilebilir. Aday kural üretimi aşamasında bu 5 gerçeğin aynı bilgiyi tekrar
  etmemesi için kural iki değerli kalıplarla (`legs(X, n)` eşitlik kalıbı) ele alınmalıdır.
- **Test kümesi optimizasyondan bağımsız tutulacak:** Fitness, parametre seçimi ve kural seçimi yalnızca
  `data/processed/train.csv` üzerinde yapılmalı; `test.csv` yalnızca nihai değerlendirmede kullanılmalıdır.
- Aşama 1 raporundaki yanlış sayılar (16 ikili özellik, 59/42'nin 15 özellik için sanılması) düzeltilmedi,
  bu raporda netleştirildi.
