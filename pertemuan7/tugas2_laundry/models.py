"""models.py - data inti: cucian milik pelanggan (pilar: enkapsulasi).

Berubah hanya jika bentuk data cucian berubah.
"""


class Cucian:
    """Menyimpan data satu bundel cucian dan menjaga nilainya valid."""

    BERAT_MIN = 0.5
    BERAT_MAKS = 20.0

    def __init__(self, pelanggan, berat_kg):
        self.pelanggan = pelanggan          # lewat setter
        self.berat_kg = berat_kg            # lewat setter

    @property
    def pelanggan(self):
        return self.__pelanggan

    @pelanggan.setter
    def pelanggan(self, nilai):
        if not str(nilai).strip():
            raise ValueError("Nama pelanggan tidak boleh kosong.")
        self.__pelanggan = str(nilai).strip().title()

    @property
    def berat_kg(self):
        return self.__berat_kg

    @berat_kg.setter
    def berat_kg(self, nilai):
        if isinstance(nilai, bool) or not isinstance(nilai, (int, float)):
            raise ValueError("Berat harus berupa angka.")
        if not self.BERAT_MIN <= nilai <= self.BERAT_MAKS:
            raise ValueError(
                f"Berat harus {self.BERAT_MIN} sampai "
                f"{self.BERAT_MAKS} kg.")
        self.__berat_kg = float(nilai)

    def __str__(self):
        return f"{self.pelanggan} ({self.berat_kg:g} kg)"
