# EKBA – Aşama 1 Teknik Raporu: Veri Seti ve Proje Altyapısı

Tarih: 22.12.2026 · Durum: Tamamlandı

## 1. Oluşturulan dosya ve klasörler

```
EKBA_Animal_Classification/
├── EKBA_Animal_Classification.ipynb   # Aşama 1 notebook'u (13 kod hücresi, çalıştırılmış)
├── PROJECT_CONTEXT.md                 # Proje bağlamı ve kalıcı kurallar
├── STAGE_01_REPORT.md                 # Bu rapor
└── data/
    └── raw/
        ├── zoo.zip                    # UCI'dan indirilen orijinal arşiv (2.496 bayt)
        ├── zoo.data                   # Ham veri, 101 satır (4.126 bayt)
        ├── zoo.names                  # Özellik açıklamaları (2.587 bayt)
        └── Index                      # Arşiv dizin dosyası (102 bayt)
```

Ham dosyalar değiştirilmeden saklanmıştır.

SHA-256 özetleri:
- `zoo.data` : `cddc71c26ab9bc82795b8f4ff114cade41885d92720c6af29ffb69bcf73f0315`
- `zoo.names`: `db3dd334beb643c9e14b75603360ea5edcac90a6ac19302e1896039f0c20d428`

## 2. Resmi veri kaynağı

- **Veri seti:** Zoo Data Set, UCI Machine Learning Repository (ID: 111)
- **Sayfa:** https://archive.ics.uci.edu/dataset/111/zoo
- **İndirme bağlantısı:** https://archive.ics.uci.edu/static/public/111/zoo.zip
- **Oluşturan:** Richard Forsyth, 15 Mayıs 1990
- Arşiv: `zoo.data` (veri), `zoo.names` (açıklama), `Index`.

## 3. Veri boyutu, sütunlar ve özellikler

- **Boyut:** 101 satır × 18 sütun
- **Veri tipleri:** 17 sütun `int64`, 1 sütun `object` (`animal_name`)
- **Bellek:** ~14,3 KB

| # | Sütun | Tip | Anlamı | Değerler |
|---|-------|-----|--------|----------|
| 0 | `animal_name` | object | Hayvan adı – **tanımlayıcı** | 100 farklı ad |
| 1 | `hair` | int64 | Kılı/kürkü var mı | 0/1 |
| 2 | `feathers` | int64 | Tüyü var mı | 0/1 |
| 3 | `eggs` | int64 | Yumurtlar mı | 0/1 |
| 4 | `milk` | int64 | Süt üretir mi | 0/1 |
| 5 | `airborne` | int64 | Uçabilir mi | 0/1 |
| 6 | `aquatic` | int64 | Suda yaşar mı | 0/1 |
| 7 | `predator` | int64 | Yırtıcı/avcı mı | 0/1 |
| 8 | `toothed` | int64 | Dişi var mı | 0/1 |
| 9 | `backbone` | int64 | Omurgası var mı | 0/1 |
| 10 | `breathes` | int64 | Nefes alır mı | 0/1 |
| 11 | `venomous` | int64 | Zehirli mi | 0/1 |
| 12 | `fins` | int64 | Yüzgeci var mı | 0/1 |
| 13 | `legs` | int64 | Bacak sayısı | {0, 2, 4, 5, 6, 8} |
| 14 | `tail` | int64 | Kuyruğu var mı | 0/1 |
| 15 | `domestic` | int64 | Evcil mi | 0/1 |
| 16 | `catsize` | int64 | Büyük kedi boyutunda mı (Dokümana göre "catsize": evcil kedi büyüklüğünde) | 0/1 |
| 17 | `class_type` | int64 | Sınıf – **hedef değişken** | 1–7 |

İkili özelliklerin tümünün yalnızca 0/1 aldığı doğrulandı (16 ikili özellik; `legs` hariç).
`legs` dağılımı: 0 → 23, 2 → 27, 4 → 38, 5 → 1, 6 → 10, 8 → 2.

## 4. Sınıflar ve örnek sayıları

| class_type | Sınıf adı | Örnek | Oran |
|-----------:|-----------|------:|-----:|
| 1 | mammal (memeli) | 41 | %40,59 |
| 2 | bird (kuş) | 20 | %19,80 |
| 3 | reptile (sürüngen) | 5 | %4,95 |
| 4 | fish (balık) | 13 | %12,87 |
| 5 | amphibian (amfibi) | 4 | %3,96 |
| 6 | insect (böcek) | 8 | %7,92 |
| 7 | invertebrate (omurgasız) | 10 | %9,90 |
| | **Toplam** | **101** | **%100** |

Sınıf dengesizliği: en kalabalık sınıf (mammal, 41) en küçük sınıfın (amphibian, 4) 10,25 katıdır.
Not: `zoo.names` sınıfları yalnızca numarayla verir; sınıf adları standart UCI karşılıklarıdır.

## 5. Eksik ve tekrarlanan kayıt kontrolü

- **Eksik değer:** 18 sütunun tamamında 0 (toplam 0).
- **Tüm sütunlara göre tekrarlanan satır:** 0.
- **Tekrarlanan hayvan adı:** 1 (`frog` iki kez). İki satır `venomous` değerinde farklıdır (0 ve 1); ikisi de sınıf 5'tir. Tekrar kayıt değildir.
- **Bilgi notu:** Ad ve sınıf dışındaki 15 özellik vektörüne göre 42 satır başka bir satırla aynı özellikleri paylaşır (ör. farklı memeliler aynı 0/1 desenine sahip olabilir). 15 özellik ölçütüne göre 59 benzersiz vektör vardır; aynı vektörü paylaşan tüm satırların sınıfı aynıdır (çelişen etiket: 0). Bu, kural tabanlı ajan için olumlu bir sonuçtur.

## 6. Yazılan temel kod blokları

```python
import pandas as pd
from pathlib import Path

RAW_DIR = Path.cwd() / "data" / "raw"
DATA_FILE = RAW_DIR / "zoo.data"

COLUMN_NAMES = [
    "animal_name", "hair", "feathers", "eggs", "milk", "airborne", "aquatic",
    "predator", "toothed", "backbone", "breathes", "venomous", "fins", "legs",
    "tail", "domestic", "catsize", "class_type",
]
df = pd.read_csv(DATA_FILE, header=None, names=COLUMN_NAMES)

df.shape                       # (101, 18)
df.head(10)
df.dtypes
df.isna().sum().sum()          # 0
df.duplicated().sum()          # 0
df["class_type"].value_counts().sort_index()
```

Gerçekler (facts) dönüşümü örneği:

```python
def animal_to_facts(row):
    facts = []
    for col in BINARY_COLS:
        if row[col] == 1:
            facts.append(f"has({row['animal_name']}, {col})")
    facts.append(f"legs({row['animal_name']}, {int(row['legs'])})")
    return facts
```

`aardvark` için çıktı: `has(aardvark, hair)`, `has(aardvark, milk)`, `has(aardvark, predator)`,
`has(aardvark, toothed)`, `has(aardvark, backbone)`, `has(aardvark, breathes)`,
`has(aardvark, catsize)`, `legs(aardvark, 4)`.

## 7. Ortam ve sürümler

- Python 3.12.5 (64-bit, Windows)
- pandas 2.3.3, numpy 1.26.4
- nbformat 5.10.4, nbclient 0.10.2, nbconvert 7.16.6, ipykernel 7.1.0
- Çekirdek: `python3`

## 8. Çalıştırma sonuçları

- Notebook `jupyter nbconvert --to notebook --execute --inplace` ile çalıştırıldı: **13 kod hücresi, 0 hata.**
- Doğrulanan çıktılar: şekil (101, 18); ilk 10 satır; veri tipleri; eksik 0; tekrar 0; sınıf dağılımı yukarıdaki gibi;
  ikili özellik kontrolü `True`; `legs` değerleri `[0, 2, 4, 5, 6, 8]`; örnek fact dönüşümü ait olduğu sınıfla tutarlı.

## 9. Karşılaşılan hatalar ve çözümleri

1. **`jupyter kernelspec list` boş dönüyordu:** `python -m jupyter kernelspec list` ile `python312` ve `python3` çekirdekleri bulundu; notebook `python3` çekirdeğiyle çalıştırıldı.
2. **İkili özellik kontrolü ilk çalıştırmada `False` döndü:** `class_type` yanlışlıkla özellik listesine dahil edilmişti; "feature" sütunları `animal_name` ve `class_type` hariç tutularak yeniden tanımlandı. Ayrıca "hayvan adı hariç tekrar" sayısı hedef değişkeni de içerdiği için yanıltıcıydı (42); özellik vektörü tanımı netleştirildi.
3. **`frog` iki kaydının aynı olduğu varsayımı düzeltildi:** İki satır `venomous` sütununda farklıdır; notebook ve `PROJECT_CONTEXT.md` buna göre güncellendi.
4. `zmq` kaynaklı `RuntimeWarning` (Proactor event loop) nbconvert çalışmasını etkilemedi; sonuç doğrulandı.

## 10. Sonraki aşamaya aktarılacak teknik bilgiler

- Veri yükleme için `COLUMN_NAMES` listesi ve `data/raw/zoo.data` yolu sabittir; `header=None` zorunludur.
- **Tanımlayıcı:** `animal_name` (kural koşullarında kullanılmaz). **Hedef:** `class_type` (1–7).
- **16 ikili özellik:** hair, feathers, eggs, milk, airborne, aquatic, predator, toothed, backbone, breathes, venomous, fins, tail, domestic, catsize.
- **1 çok değerli özellik:** `legs` ∈ {0, 2, 4, 5, 6, 8} → gerçek olarak `legs(X, n)` biçiminde veya eşitlik koşullarıyla kullanılmalıdır.
- Eksik değer yok; ön işleme (imputation) gerekmez.
- Sınıf dağılımı dengesiz (4–41); değerlendirmede sınıf bazlı sonuçlar (precision/recall/confusion matrix) raporlanmalıdır.
- 15 özellik vektörüne göre 59 benzersiz vektör vardır (42 satır başka satırlarla aynı vektörü paylaşır); aynı vektörü paylaşan satırların tümü aynı sınıfa aittir (çelişen etiket: 0).
- Eğitim-test ayrımı, sınıflandırma, genetik algoritma ve grafik üretimi henüz yapılmadı.
