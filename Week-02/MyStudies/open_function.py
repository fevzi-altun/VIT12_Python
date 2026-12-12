"""
open(dosya_adi, mode='r', buffering=-1, encoding=None,
...      errors=None, newline=None, closefd=True, opener=None)

mode degerleri
Karakter	Anlamı
‘r’	Okuma kipidir. Öntanımlı değer budur.
‘w’	Yazma kipidir. Eğer belirtilen adda dosya zaten varsa o dosya silinir.
‘x’	Yeni bir dosya oluşturulup yazma kipinde açılır.
‘a’	Dosya ekleme kipinde açılır. Bu kip ile, varolan bir dosyanın sonuna eklemeler yapılabilir.
‘b’	Dosyaları ikili kipte açmak için kullanılır.
‘t’	Dosyaları metin kipinde açmak için kullanılır. Öntanımlı değerdir.
‘+’	Aynı dosya üzerinde hem okuma hem de yazma işlemleri yapılmasını sağlar.

buffering = 0 : dosyaya işlenecek veriler tampona alınmadan doğrudan dosyaya işlenir 
                binary kipte etkindir. 

buffering = 1: veriler tampona alınarak dosyaya satir satir eklenir

encoding='utf-8' : turkce karakterler icin

errors = strict : ValueError hatasi vrir
errors = ignore : hata vermeden devam eder
errors = replace : yazilamayan deger "?" olarak yazilir
newline='\n' : her satir sonuna eklenir
"""
import io
print(f"sistemin kabul ettigi buffer size: {io.DEFAULT_BUFFER_SIZE}")

f = open('ni.txt', 'w', buffering=1)
f.write('birinci satır\n')

f.write('ikinci\"0x509" satır\n')

f.write('aaa')

f.write('\n')
