import matplotlib.pyplot as plt

#daftar titik menggunakan struktur data list

titik = [
    (4, 3, 'A', 'red'),
    (3, 5, 'B', 'blue'),
    (5, 7, 'C', 'green'),
    (5, 8, 'D', 'orange'),
    (1, 11, 'E', 'purple')
]

#memisahkan titik, label, dan warna pada struktur data list
x = [t[0] for t in titik]
y = [t[1] for t in titik]
label = [t[2] for t in titik]
warna = [t[3] for t in titik]

# Gambar titik menggunakan plot
plt.figure(figsize=(5, 5)) # memebrikan ukuran wondow
plt.scatter(x, y, c=warna, s=50) # scatter menggambar titik dengan parameter x, y, warna dan skala diameter

# Memebrikan keterangan atau anotasi di area koordinat
for (xi, yi, lab, warna_titik) in titik:
    plt.annotate(f'{lab} ({xi}, {yi})', (xi, yi), xytext=(5,5), textcoords='offset points', fontsize=12)

# f'{lab} ({xi}, {yi})' keterangan yang di tampilkan
# xytext=(0,0) tata letak keterangan agar tidak bertabarakan dengan point / titik
# textcoords='offset points', menandakan bahwa satuan xytext=(5,5) adalah bukan nilai koordinat tetapi nilai point yang relativ


plt.xlim(0, 9) # menentukan batas  line koorinat
plt.ylim(0, 12) # menentukan batas  line koorinat
plt.xticks(range(0, 9, 1))  # menampilkan angka dengan counter range 0 sampai 8 increment 1
plt.yticks(range(0, 12, 1)) # menampilkan angka dengan counter range 0 sampai 11 increment 1

plt.xlabel('Sumbu X')
plt.ylabel('Sumbu Y')
plt.title('Gambar koordinat dengan 5 titik yang berbeda')
plt.grid(True, linestyle='--', alpha=1) # Menampilkan grid dengan style -- dengan tranparan garis alpha 1
plt.show()
