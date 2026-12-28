# Hangi oturumlar satın almayla sonuçlanıyor?

Bir çevrimiçi mağazadaki 12.330 oturumun 1.908'i alışverişle bitti. Herkese “satın almaz” diyen bir model yaklaşık **%84,5 doğruluk** alırken tek bir alıcı bile bulamaz. Bu çalışmada alıcıları sıralama ve karar eşiği seçme problemlerini ayrı ayrı inceliyoruz.

**Ana bulgu** · Testte 0,50 yerine 0,19 eşiği kullanıldığında 195 ek satın alma yakalandı. Bunun karşılığında 504 ek yanlış alarm oluştu.

[Deney sonuçları](results.json) · [Eşik tablosu](validation.csv) · [Sunum ve sorular](SUNUM.md) · [Python alıştırmaları](https://github.com/omerburakkarakaya0/veri-madenciligi-atolyesi)

![Aylık dönüşüm ve değişkenlerin sıralama performansına etkisi](analysis.png)

Eğitim örneğinde kasım ayında oturumların %25,7'si, şubatta %1,8'i satın almayla sonuçlandı. Grafikte veri bulunmayan aylar gösterilmedi. Sağda, doğrulama kümesinde her sütunu beş kez karıştırınca ortalama kesinliğin (AP) ne kadar düştüğünü görüyoruz. Model en çok çıkış oranı, ürün sayfalarında geçen süre ve ay bilgisinden yararlandı. Bu gözlem bir neden-sonuç ilişkisi kurmaz.

## Deney düzeni

1. Her satır ayrı bir kullanıcı oturumunu temsil ediyor. Hedef sütun Revenue. Eksik değer yok. 125 satır önceki satırlarla tamamen aynı. Farklı kullanıcılar aynı davranışı gösterebildiği için bu satırlar korundu.
2. PageValues sayfaların işlem değeriyle ilişkili ve hesaplama zamanını doğrulayamıyoruz. Hedef bilgisinin girdilere karışma riskini azaltmak için bu sütunu çıkardık. Kalan 16 girdisi aynı olan oturumlar aynı grupta tutuldu.
3. StratifiedGroupKFold ile beş parçadan üçü eğitim (7.398), biri doğrulama (2.466), biri test (2.466) için ayrıldı. Pozitif sayıları sırasıyla 1.144, 382 ve 382. Kategoriler gösterge sütunlarına dönüştürüldü. Sayısal girdiler standartlaştırıldı. Tüm dönüşümler eğitimde öğrenildi.
4. Doğrulamada AP en yüksek modeli seçtik. AP, farklı duyarlılık düzeylerindeki kesinliği duyarlılık artışlarıyla ağırlıklandırır. Ardından 0,01 ile 0,99 arasında 99 eşiği deneyerek kesinlik ve duyarlılığın harmonik ortalaması olan F1'i en yüksek yapan değeri aldık.

| Aday | Doğrulama AP |
|---|---:|
| Eğitimdeki pozitif oranını veren sabit model | 0,1549 |
| Lojistik regresyon | 0,3309 |
| Karar ağacı, derinlik 5 | 0,3088 |
| HistGradientBoosting, en fazla 7 yaprak | 0,3494 |
| HistGradientBoosting, en fazla 15 yaprak | **0,3518** |

İki boosting ayarı arasındaki fark küçük. Tek bölmede alınan bu sonuç kalıcı üstünlük kanıtı sayılmaz. Seçilen model, sayısal değerleri aralıklara ayırır ve her aşamada önceki tahminlerin hatasını azaltmaya çalışan bir ağaç ekler.

## Ayrılmış test sonuçları

**AP 0,3780 · ROC-AUC 0,7779**. Bu iki ölçü sıralamayı değerlendirir. Aşağıdaki kararlar aynı modelin aynı skorlarından üretildi.

| Eşik | Doğru pozitif | Yanlış pozitif | Kaçan alıcı | Doğru negatif | Kesinlik | Duyarlılık | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0,50 | 48 | 43 | 334 | 2.041 | %52,7 | %12,6 | 0,203 |
| 0,19 | 243 | 547 | 139 | 1.537 | %30,8 | %63,6 | 0,415 |

0,19 eşiğinde işaretlenen 790 oturumdan 243'ü gerçek alıcı. Yanlış alarm maliyeti yüksekse bu eşik pahalı olabilir. Model tamamlanmış oturum özetlerini kullanıyor. Ziyaretin ilk dakikalarında çalışıp çalışmadığını görmek için o anda kaydedilmiş girdiler ve daha sonraki bir döneme ait test verisi gerekir. Kampanya etkisi ayrıca deneyle ölçülmelidir.

## Çalıştırma

[demo.html](demo.html) dosyasını indirip tarayıcıda aç. Kaydırıcı yalnızca doğrulama sonuçlarını kullanır. Test tablosuyla sayılar bu yüzden farklıdır. Modeli yeniden eğitmek için Python 3.13 ile depo kökünde çalıştır.

```sh
python -m pip install -r requirements.txt
python analyze.py
python check.py
```

Veri dosyası depoda bulunur. Betik sonuçları, grafiği ve çevrimdışı demoyu yeniler. Doğrulamalar veri bölmesini, eşik seçimini ve hata sayılarını sınar.

## Kaynaklar

Sakar, C. & Kastro, Y. (2018). [Online Shoppers Purchasing Intention Dataset](https://doi.org/10.24432/C5F88Q). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Orijinal CSV, sessions.csv adıyla sunuldu. Dönüşümler analyze.py içinde yapılır.

Model karşılaştırması ve eşik analizi için incelenen ders projesi [Telecom Customer Churn Prediction](https://github.com/EmreBEYS/Telecom-Customer-Churn-Prediction). Buradaki veri, deney ve uygulama kodu bu çalışma için ayrı hazırlandı.
