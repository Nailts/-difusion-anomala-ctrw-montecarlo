# 🔬 Modelamiento Físico-Computacional de Procesos Difusivos Anómalos

**CTRW + Monte Carlo | C++ | Python**

[![Made with C++](https://img.shields.io/badge/Made%20with-C%2B%2B-blue.svg)](https://isocpp.org/)
[![Python](https://img.shields.io/badge/Python-3.6%2B-yellow.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-Academic%20Use-green.svg)]()

---

## 📋 Información del Proyecto

| Campo | Información |
|:------|:------------|
| **Asignatura** | Física Computacional II |
| **Programa** | Física |
| **Facultad** | Ciencias Matemáticas y Naturales |
| **Autores** | Laura Riaño & Steven Cardenas |
| **Profesor** | John Hernan Diaz Forero |
| **Universidad** | Universidad Distrital Francisco José de Caldas |


---

## 🎯 Descripción

Simulador de **Caminata Aleatoria en Tiempo Continuo (CTRW)** para estudiar **difusión anómala** mediante el método de **Monte Carlo**. Implementa tres regímenes difusivos:

| Régimen | Exponente | Característica |
|:--------|:---------:|:---------------|
| **Subdifusión** | α < 1 | Tiempos de espera largos (Pareto) |
| **Difusión Normal** | α = 1 | Movimiento Browniano estándar |
| **Superdifusión** | α > 1 | Saltos grandes (Lévy) |

---

## 📁 Estructura del Proyecto
├── include/ # Archivos .hpp
├── src/ # Archivos .cpp
├── scripts/ # Visualización en Python
├── results/ # Datos, gráficas y GIFs
├── Makefile
└── README.md   


---

## ⚙️ Compilación y Ejecución

### 1. Compilar
```bash
make compile

./simulador_ctrw

Ejecutar (modo interactivo)

Ejecutar todo automáticamente

make all

Limpiar

make clean_all
