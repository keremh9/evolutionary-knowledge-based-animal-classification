# Dört kişilik kod öğrenme rehberi

Bu notlar ezber değil, Notebook üzerinde kodu açarak çalışmak içindir. Toplam sunum süresi 300 saniye; kişi başına yaklaşık 75 saniye. Hazır sonuçlar gerçek deneye dayanır.

## 1. kişi – Veri seti ve bilgi tabanı
**Notebook bölümü:** Aşama 1–2.
- 101 örnek, 15 ikili ve 1 çok değerli özellik (legs), 7 sınıf. animal_name ve sample_id tanımlayıcıdır, hedef class_type'tır.
- `animal_to_facts`, her satırı 21 mantıksal gerçeğe dönüştürür; has/not_has, legs/legs_not. Örnek: has(S001,milk). Özelliğin yokluğu ve bilinmemesi aynı şey değildir.
- `vector_key`: 16 özelliği temsil eder. Aynı vektör iki farklı kümeye düşmez. 80 eğitim, 21 test; eğitimde 51, testte 8 farklı vektör vardır.
- TEST_RATIO artırılırsa daha fazla kayıt teste ayrılabilir, ancak gruplar bölünemediğinden oran tam olmayabilir. RANDOM_SEED değişirse eşit büyüklükteki grupların seçimi değişebilir.
**Hoca sorarsa:** Hayvan adı neden kullanılmaz? Çünkü isim ezberletmek istemiyoruz. 0 neden bilinmeyen değil? İkili öznitelik veri setinde açıkça yoktur.

## 2. kişi – Klasik bilgi tabanlı ajan
**Notebook bölümü:** 3.
- Rule: koşullar, sonuç ve gerekçe. TELL: gerçekleri sample_id altında saklar. ASK: koşulların tamamı eşleşen kuralları bulur, sınıf çıkarır, tetiklenen kuralları listeler.
- 8 kural 7 sınıfı kapsar. M01 süt üretir -> memeli; M02 kuş tüyü -> kuş. FOL'un sınırlı bir Horn-kural örneği; genel teorem ispatlaması değil.
- UNKNOWN: hiçbir kural eşleşmez. CONFLICT: iki farklı sınıf çıkar. İki kural aynı sınıfı çıkarıyorsa çelişki yoktur.
- `rule_from_features("M02", [("feathers",1), ("airborne",1)],2)` şeklinde ek koşul getirmek uçamayan kuşlarda bu kuralı engeller. Bu yalnızca açıklama amaçlı değişikliktir; teslim deneyini değiştirmeyin.
**Hoca sorarsa:** ASK gerçek olmayan sınıfı nereden çıkarır? Manuel veya aktif kuralın sonucundan. İleri zincirleme neden bir tur? Sonuçlar yeni kural koşulu olmadığı için.

## 3. kişi – Genetik algoritma
**Notebook bölümü:** 4.
- 8 manuel + 54 eğitim verisinden türetilen aday = 62 kural. Kromozom 62 bit; 1 = aktif, 0 = pasif.
- `RuleScorer` eşleşmeleri önceden hesaplayıp fitness'i hızlandırır; doğrudan TELL/ASK ile birebir aynı tahmin ürettiği kontrol edildi.
- Fitness: accuracy − 0.002 × rule_count − 0.0005 × atom_count − 0.10 × conflict_rate.
- `genetic_search` 40 birey, 35 nesil ve başlangıç, 1440 fitness çağrısı. `tournament` 3 adaydan iyisini seçer. `crossover` tek noktada karıştırır. `mutate` bitleri çevirir. Elitizm en iyi adayı korur.
- GENERATIONS artarsa daha çok arama yapılır. MUTATION_RATE = 0 ise mutasyon kapalı, 1 ise tüm bitler terslenir; yüksek mutasyon iyi çözümleri bozabilir. CROSSOVER_RATE = 0 ise çaprazlama kapalı. RULE_PENALTY yükselirse daha az kural tercih edilir, genelleme garantisi yoktur.
- Random search aynı aday havuzu, fitness, başlangıç dağılımı ve 1440 değerlendirme bütçesiyle evrimsel seçim olmadan arama yapar.
**Hoca sorarsa:** Genetik algoritma yeni hayvan özellikleri öğreniyor mu? Hayır, aday mantıksal kuralların en uygun alt kümesini arıyor. GA'nın eğitim doğruluğu %100; iyileşme fitness/karmaşıklık üzerinden, test başarısı garanti değil.

## 4. kişi – Deney ve sonuçlar
**Notebook bölümü:** 5 ve sonuç.
- 10 seed (42–51) ile GA ve random tekrarlandı; test 21 hayvan, tek sabit ayrım. Fitness sadece eğitimde. Nihai modeller eğitim fitness'ıyla seçilip kaydedildi.
- Klasik test doğruluğu %90,48 (19/21); Random ortalama %85,71; GA ortalama %82,86. Eğitim fitness'ıyla seçilen tek GA %85,71 (18/21). GA ortalama 22,8 atom kullanırken klasik 28 atom; daha kompakt koşullar fakat daha düşük test başarısı.
- Accuracy doğru/21, macro-F1 yedi sınıfı eşit ağırlıklandırır. UNKNOWN ve CONFLICT başarısız tahmin. Confusion matrix satır gerçek sınıf, sütun tahmin.
- 7 grafik: sınıf dağılımı, test accuracy/F1, eğitim fitness yakınsaması, confusion matrix, kural karmaşıklığı, mutasyon duyarlılığı (yalnız eğitim), çalışma maliyeti.
- Her hata 4,76 puan. Tek sınıf örnekleri, 8 test vektörü nedeniyle genellemeye ilişkin güçlü sonuç çıkarılmaz. Fiziksel donanım süreleri etkiler.
**Hoca sorarsa:** Neden GA daha az doğru? Model eğitimde yüksek fitness bulsa da daha kompakt kurallar yeni örneklerde bilgi kaybı yapabilir; küçük test kümesi de oynak. Biz sonuçları uydurmadan raporladık.
