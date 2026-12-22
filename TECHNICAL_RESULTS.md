# Teknik sonuç raporu — EKBA

## Doğrulanmış altyapı
- Orijinal UCI Zoo veri seti: 101 kayıt, 16 özellik, 7 sınıf. 80 eğitim / 21 test. 51 / 8 benzersiz vektör grubu.
- Ham veri ve daha önce kaydedilmiş eğitim/test CSV dosyaları değiştirilmedi. Özellik vektörü ve sample_id kesişimi 0.
- Kaynak: https://archive.ics.uci.edu/dataset/111/zoo. Teknik kılavuz: hocanın AIMA_PROJECTS belgesi Project 01 ve ortak araştırma çerçevesi.
- 33 Notebook kod hücresi tek işlem içi IPython ile gerçek olarak, ardışık ve hatasız çalıştırıldı. Normal TCP/IPC Jupyter kernel başlatma çalışma ortamında işletim sistemi soket kısıtı nedeniyle başarısız oldu; normal Windows Jupyter çalışması bu ortamda ayrıca denenemedi.
- Önceki Notebook eğitim ve test ayrımını birlikte hazırlıyordu; test önizlemesi kaldırıldı. Test verisi yalnız nihai model değerlendirmesinde kullanıldı; önceki harici ajanın test dosyasını incelemiş olup olmadığı kesin olarak doğrulanamaz.

## Yöntem
- 8 manuel Horn kuralı; 54 ek aday yalnız eğitimdeki farklı vektör gruplarından çıkarıldı. TELL/ASK, UNKNOWN ve CONFLICT açıkça tanımlandı.
- Kromozom 62 bit. Fitness = accuracy − 0.002×etkin kural − 0.0005×atom − 0.10×çelişki oranı.
- Manuel ajan optimizasyon yapmaz. GA ve rastgele arama aynı başlangıç dağılımı (aktivasyon olasılığı 0.2), aynı kural havuzu, aynı fitness ve 1440 değerlendirme bütçesi. 10 ayrı seed 42–51.
- GA: popülasyon 40, nesil 35 (+ başlangıç), mutasyon 0.04, çaprazlama 0.8, turnuva 3, elitizm 1. Duyarlılık: 0 / 0.04 / 0.15 mutasyon, 5 eğitim koşusu.
- Eğitimde her iki arama yöntemi ve klasik ajan %100 doğruluk elde etti. GA fitness/kural atomu açısından daha kompakt modeller buldu. Bu, test doğruluğunda iyileşme garantisi değildir.

## Nihai test (10 bağımsız tohumun ortalaması; klasik tek deterministik model)
| Yöntem | Accuracy | Macro F1 | Aktif kural | Koşul atomu | Çelişki sayısı |
|---|---:|---:|---:|---:|---:|
| Manual | %90.48 | 0.8095 | 8.00 | 28.00 | 0.00 |
| Random | %85.71 | 0.6524 | 10.30 | 26.40 | 0.00 |
| GA | %82.86 | 0.6415 | 9.20 | 22.80 | 0.30 |

## Eğitim fitness ile seçilen temsili modeller
| Yöntem | Seed | Doğru | Yanlış sınıf | UNKNOWN | CONFLICT | Accuracy | Aktif kural | Koşul atomu |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Manual | — | 19 | 2 | 0 | 0 | %90.48 | 8 | 28 |
| GA | 51 | 18 | 2 | 1 | 0 | %85.71 | 8 | 19 |
| Random | 42 | 18 | 2 | 1 | 0 | %85.71 | 10 | 24 |

## Eğitim fitness ve çalışma maliyeti
| Yöntem | Ortalama en iyi fitness | Standart sapma | Maksimum fitness | Ortalama arama saniyesi |
|---|---:|---:|---:|---:|
| Manual | 0.9700 | — | 0.9700 | 0 |
| Random | 0.9662 | 0.0021 | 0.9680 | 0.0999 |
| GA | 0.9702 | 0.0027 | 0.9745 | 0.1258 |

Ortak ön işlem: aday üretimi 0.1347 sn; eğitim eşleşme matrisi 0.0076 sn. Bu süreler arama grafiğinden ayrı raporlandı.

## Duyarlılık deneyi (yalnız eğitim, 5 tohum)
| Mutasyon | Ortalama fitness | Standart sapma | Ortalama etkin kural |
|---:|---:|---:|---:|
| %0 | 0.9675 | 0.0034 | 9.80 |
| %4 | 0.9699 | 0.0022 | 9.40 |
| %15 | 0.9559 | 0.0054 | 13.20 |

## Bulgular ve sınırlılıklar
- GA ortalama eğitim fitness’ını rastgele aramaya göre yükseltti; klasik sisteme göre testte düşüş gözlendi. Testte ortalama etkin kural sayısı GA 9.2 > klasik 8; buna rağmen koşul atomu GA 22.8 < klasik 28. Dolayısıyla yalnızca atom karmaşıklığında azalma olduğu söylenebilir.
- 21 test kaydının her biri doğruluğu 4,76 yüzde puan değiştirir; testte yalnız sekiz vektör grubu vardır. Sınıf başına küçük örnek sayıları ve sabit bölme, genelleme iddialarını sınırlar.
- Standart sapma ve %95 t güven aralıkları 10 tohumun aynı test kümesindeki sonuçlarını özetler. Test popülasyonuna ilişkin genelleme güven aralığı değildir. Ham t aralıkları sayım/metrik sınırlarının dışına çıkabilir; bu nedenle grafiklerde SD gösterildi.
- Aday kural keşfi, basit sınırlı Horn biçiminde ve veri setine özgü sezgisel kurallarla yapılır. Biyolojik taksonomiye evrensel tanı kuralı olarak uygulanamaz.
- Test sonuçları görüldükten sonra kurallar ve parametreler değiştirilmedi. İkinci Notebook yürütmesinde sadece grafik okunurluğu ve ortak ön işlem süre ölçümü eklendi; locked_models.json içeriği byte düzeyinde aynı kaldı.
- Akademik literatür incelemesi (5–10 kaynak), resmi Word raporu ve PowerPoint sunumu ayrı aşamada hazırlanacaktır.

## Kontrol dosyaları
- candidate_rules.csv, training_runs.csv, fitness_history.csv, mutation_sensitivity.csv, locked_models.json, test_runs.csv, representative_results.csv, representative_predictions.csv, per_class_metrics.csv, summary_statistics.csv, shared_setup_cost.csv, environment.json.
- Her grafiğin yüksek çözünürlüklü PNG dosyası results/figures içinde bulunmaktadır.
