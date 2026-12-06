import matplotlib.pyplot as plt
import numpy as np

# Cargar imagen con mensaje oculto
oculta = plt.imread("mensaje_oculto.png")[:, :, :3].astype(np.float64)

if oculta.max() <= 1.0:
  oculta = oculta * 255.0

oculta = oculta.astype(np.int32)

# Extraer canal azul y aplicar: M_recuperado = (B_secreto mod 2) * 255
B_secreto = oculta[:, :, 2]
M_recuperado = ((B_secreto % 2) * 255).astype(np.uint8)

# Guardar y mostrar el mensaje recuperado
plt.imsave("mensaje_extraido.png", M_recuperado, cmap="gray")

plt.figure(figsize=(6, 5))
plt.imshow(M_recuperado, cmap="gray")
plt.title("Mensaje recuperado")
plt.axis("off")
plt.show()