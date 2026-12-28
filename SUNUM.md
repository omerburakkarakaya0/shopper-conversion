# Üç dakikalık sınıf sunumu

**0–30 saniye · Problemi tanıt.** “Bir mağazada her 100 oturumdan yaklaşık 15'i satışla bitiyor. Herkese hayır diyerek %85'e yakın doğruluk elde edebilirim. Peki o zaman gerçek alıcılardan kaçını bulmuş olurum?” Cevap sıfır. Bu nedenle alıcıları bulma oranını da ölçüyoruz.

**30–75 saniye · Veriyi ve grafiği göster.** Her satır bir oturum. Revenue sonucu gösteriyor. PageValues işlem bilgisi taşıyabileceği için çıkarıldı. Çıkış oranını karıştırınca modelin performansının nasıl değiştiğini sağdaki grafikte göster. Gözlenen ilişkinin sebep olduğunu söyleme.

**75–120 saniye · Model seçimini anlat.** Eğitim verisiyle adayları kurduk. Doğrulamada satın alanları üst sıralara en iyi taşıyan yöntemi AP ile seçtik. Seçilen yöntemde ağaçlar sırayla öğreniyor. Her yeni ağaç öncekilerin hatasını azaltmaya çalışıyor.

**120–160 saniye · demo.html dosyasını aç.** Önce 0,50 düğmesine bas. 30 gerçek satın alma yakalandı, 32 yanlış alarm var. En yüksek F1 düğmesine bas. 249 satın alma yakalandı, 528 yanlış alarm var. Bunlar doğrulama sayıları.

**160–180 saniye · Test tablosuna dön.** Daha önce seçimlerde kullanmadığımız testte 382 alıcının 243'ü bulundu. İşaretlenen 790 oturumun 547'si yanlış alarm. Bir teklif göndermenin maliyetini bilmeden bu kararı kârlı ilan edemeyiz.

## Sözlüde gelebilecek sorular

- **Kesinlik ile duyarlılık neden farklı?** Kesinlik işaretlenenlerin kaçının alıcı olduğunu ölçer (243/790). Duyarlılık gerçek alıcıların kaçını bulduğumuzu ölçer (243/382).
- **Eşiği düşürünce ne değişir?** Daha düşük skorlar da pozitif sayılır. Modelin parametreleri değişmez.
- **F1 nasıl hesaplanır?** 2 × kesinlik × duyarlılık / (kesinlik + duyarlılık). Yanlış alarm ve kaçırma maliyetlerini doğrudan ölçmez.
- **Testte neden eşik seçmedik?** Test sonucuna bakarak karar verirsek son ölçüm seçimlerimizden etkilenir.
- **0,19 skoru kesin %19 olasılık mı?** Kalibrasyonu ayrıca sınamadık. Burada karar sınırı olarak kullandık.
- **Bir sonraki deney ne olurdu?** İlk beş dakikalık veriyi toplayıp daha sonraki aylarda test etmek.
