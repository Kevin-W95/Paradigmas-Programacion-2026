import matplotlib.pyplot as plt
import numpy as np

# Cargar imágenes 
portadora = plt.imread("paisaje.png")[:, :, :3].astype(np.float64)
secreta = plt.imread("secreta.png")[:, :, :3].astype(np.float64)

# Si vienen en escala [0, 1], pasar a [0, 255]
if portadora.max() <= 1.0:
    portadora = portadora * 255.0
if secreta.max() <= 1.0:
    secreta = secreta * 255.0

portadora = portadora.astype(np.int32)

# Escala de grises: Y = 0.2989 R + 0.5870 G + 0.1140 B
Y = (
    0.2989 * secreta[:, :, 0]
    + 0.5870 * secreta[:, :, 1]
    + 0.1140 * secreta[:, :, 2]
)

# Umbral: fondo blanco (~255) -> 0, texto negro (~0) -> 1
M_bin = (Y < 128).astype(np.int32)

# Canal azul par: B_par = B - (B mod 2)
B = portadora[:, :, 2]
B_par = B - (B % 2)

# Sumar mensaje: B_secreto = B_par + M_bin
B_secreto = B_par + M_bin

# Copiar imagen y reemplazar canal azul
oculta = portadora.copy()
oculta[:, :, 2] = B_secreto

# Guardar en PNG para no perder el mensaje
plt.imsave("mensaje_oculto.png", oculta.astype(np.uint8))

# Mostrar ambas imágenes
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
ax1.imshow(portadora.astype(np.uint8))
ax1.set_title("Portadora")
ax1.axis("off")

ax2.imshow(oculta.astype(np.uint8))
ax2.set_title("Con mensaje oculto")
ax2.axis("off")

plt.show()