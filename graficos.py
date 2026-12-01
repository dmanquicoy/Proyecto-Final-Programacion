import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from operaciones import arriendos_por_categoria, equipos_mas_arrendados


def grafico_arriendos_por_categoria():
    datos = arriendos_por_categoria()
    nombres = [nombre for nombre, _ in datos]
    cantidades = [cantidad for _, cantidad in datos]

    plt.figure("Arriendos por categoría")
    plt.bar(nombres, cantidades, color="steelblue")
    plt.title("Cantidad de arriendos por categoría")
    plt.xlabel("Categoría")
    plt.ylabel("Arriendos")
    plt.gca().yaxis.set_major_locator(MaxNLocator(integer=True))
    plt.tight_layout()


def grafico_equipos_mas_arrendados():
    datos = equipos_mas_arrendados(5)
    nombres = [nombre for nombre, _ in datos][::-1]
    cantidades = [cantidad for _, cantidad in datos][::-1]

    plt.figure("Equipos más arrendados")
    plt.barh(nombres, cantidades, color="seagreen")
    plt.title("Equipos con mayor número de arriendos")
    plt.xlabel("Arriendos")
    plt.ylabel("Equipo")
    plt.gca().xaxis.set_major_locator(MaxNLocator(integer=True))
    plt.tight_layout()


def mostrar_graficos():
    datos = equipos_mas_arrendados(5)
    if not datos:
        raise ValueError("No hay arriendos registrados para graficar.")
    grafico_arriendos_por_categoria()
    grafico_equipos_mas_arrendados()
    plt.show()