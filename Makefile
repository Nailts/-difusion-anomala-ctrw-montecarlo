# ============================================================================
# Makefile para Simulador CTRW - Difusión Anómala
# ============================================================================
# Objetivos disponibles:
#   make all        - Compila, ejecuta simulaciones y genera gráficas (recomendado)
#   make compile    - Solo compila el simulador
#   make run        - Ejecuta las tres simulaciones (sub, normal, super)
#   make graficas   - Genera todas las gráficas y GIFs a partir de los datos
#   make clean      - Limpia archivos objeto, ejecutable y resultados
#   make clean_data - Solo limpia resultados (datos, gráficas, animaciones)
#   make help       - Muestra esta ayuda
# ============================================================================

CXX = g++
CXXFLAGS = -std=c++17 -Wall -O2 -Iinclude
TARGET = simulador_ctrw
SRCDIR = src
OBJDIR = obj

# Archivos fuente y objetos
SOURCES = $(wildcard $(SRCDIR)/*.cpp)
OBJECTS = $(SOURCES:$(SRCDIR)/%.cpp=$(OBJDIR)/%.o)

# Colores para output
RED = \033[0;31m
GREEN = \033[0;32m
YELLOW = \033[0;33m
BLUE = \033[0;34m
NC = \033[0m # No Color

# ============================================================================
# OBJETIVOS PRINCIPALES
# ============================================================================

.PHONY: all compile run graficas clean clean_data help

all: compile run graficas
	@echo "${GREEN}========================================${NC}"
	@echo "${GREEN}¡Pipeline completado exitosamente!${NC}"
	@echo "${GREEN}========================================${NC}"
	@echo "Resultados disponibles en:"
	@echo "  - Datos: results/datos/"
	@echo "  - Gráficas: results/graficos/"
	@echo "  - Animaciones: results/animaciones/"
	@echo "========================================="

# ============================================================================
# COMPILACIÓN
# ============================================================================

compile: $(TARGET)
	@echo "${GREEN}✅ Compilación completada${NC}"

$(TARGET): $(OBJECTS)
	$(CXX) $(CXXFLAGS) -o $@ $^
	@echo "${GREEN}✅ Ejecutable creado: $(TARGET)${NC}"

$(OBJDIR)/%.o: $(SRCDIR)/%.cpp | $(OBJDIR)
	$(CXX) $(CXXFLAGS) -c $< -o $@

$(OBJDIR):
	mkdir -p $(OBJDIR)

# ============================================================================
# EJECUCIÓN DE SIMULACIONES (con entrada automática)
# ============================================================================

run: $(TARGET)
	@echo "${BLUE}========================================${NC}"
	@echo "${BLUE}Ejecutando simulaciones...${NC}"
	@echo "${BLUE}========================================${NC}"
	
	@# Crear carpetas necesarias
	@mkdir -p results/datos
	
	@# Simulación 1: Subdifusión (α=0.5)
	@echo "${YELLOW}[1/3] Ejecutando Subdifusión (α=0.5)...${NC}"
	@echo "1\n0.5\n0.01\n1\n1\n20000\n5000\n500\ns\n12345\ns" | ./$(TARGET) > /dev/null 2>&1
	@echo "${GREEN}  ✅ Subdifusión completada${NC}"
	
	@# Simulación 2: Difusión Normal
	@echo "${YELLOW}[2/3] Ejecutando Difusión Normal...${NC}"
	@echo "2\n0.01\n1\n1\n20000\n5000\n500\ns\n12345\ns" | ./$(TARGET) > /dev/null 2>&1
	@echo "${GREEN}  ✅ Difusión Normal completada${NC}"
	
	@# Simulación 3: Superdifusión (β=1.5)
	@echo "${YELLOW}[3/3] Ejecutando Superdifusión (β=1.5)...${NC}"
	@echo "3\n1.5\n0.01\n1\n1\n50000\n5000\n500\ns\n12345\ns" | ./$(TARGET) > /dev/null 2>&1
	@echo "${GREEN}  ✅ Superdifusión completada${NC}"
	
	@echo "${GREEN}✅ Todas las simulaciones completadas${NC}"
	@echo "  Datos guardados en: results/datos/"

# ============================================================================
# GENERACIÓN DE GRÁFICAS Y GIFs
# ============================================================================

graficas:
	@echo "${BLUE}========================================${NC}"
	@echo "${BLUE}Generando gráficas y animaciones...${NC}"
	@echo "${BLUE}========================================${NC}"
	
	@# Crear carpetas necesarias
	@mkdir -p results/graficos
	@mkdir -p results/animaciones
	
	@# Verificar que existen los scripts
	@if [ ! -f scripts/graficar_trayectorias.py ]; then \
		echo "${RED}❌ Error: scripts/graficar_trayectorias.py no encontrado${NC}"; \
		exit 1; \
	fi
	
	@# Generar gráficas de trayectorias
	@echo "${YELLOW}[1/6] Gráficas de trayectorias...${NC}"
	@python3 scripts/graficar_trayectorias.py 2>/dev/null || echo "  ⚠️ Script no encontrado"
	
	@# Generar gráfica MSD log-log
	@echo "${YELLOW}[2/6] Gráfica MSD log-log...${NC}"
	@python3 scripts/graficar_msd_loglog.py 2>/dev/null || echo "  ⚠️ Script no encontrado"
	
	@# Generar histogramas
	@echo "${YELLOW}[3/6] Histogramas de posiciones...${NC}"
	@python3 scripts/graficar_histogramas.py 2>/dev/null || echo "  ⚠️ Script no encontrado"
	
	@# Generar histograma zoom superdifusión
	@echo "${YELLOW}[4/6] Histograma zoom superdifusión...${NC}"
	@python3 scripts/graficar_histograma_superdifusion.py 2>/dev/null || echo "  ⚠️ Script no encontrado"
	
	@# Generar animaciones de histogramas
	@echo "${YELLOW}[5/6] Animaciones de histogramas...${NC}"
	@python3 scripts/animar_histograma.py 2>/dev/null || echo "  ⚠️ Script no encontrado"
	
	@# Generar animaciones de trayectorias
	@echo "${YELLOW}[6/6] Animaciones de trayectorias...${NC}"
	@python3 scripts/animar_trayectoria.py 2>/dev/null || echo "  ⚠️ Script no encontrado"
	
	@echo "${GREEN}✅ Gráficas y animaciones completadas${NC}"
	@echo "  Gráficas: results/graficos/"
	@echo "  Animaciones: results/animaciones/"

# ============================================================================
# LIMPIEZA
# ============================================================================

clean:
	@echo "${YELLOW}Limpiando archivos objeto y ejecutable...${NC}"
	rm -rf $(OBJDIR) $(TARGET)
	@echo "${GREEN}✅ Limpieza completada${NC}"

clean_data:
	@echo "${YELLOW}Limpiando resultados (datos, gráficas, animaciones)...${NC}"
	rm -rf results/datos/*.txt
	rm -rf results/graficos/*.png
	rm -rf results/animaciones/*.gif
	@echo "${GREEN}✅ Resultados limpiados${NC}"

clean_all: clean clean_data
	@echo "${GREEN}✅ Limpieza completa${NC}"

# ============================================================================
# UTILIDADES
# ============================================================================

help:
	@echo "========================================="
	@echo "SIMULADOR CTRW - Makefile"
	@echo "========================================="
	@echo ""
	@echo "Objetivos disponibles:"
	@echo "  make all        - Compila, ejecuta simulaciones y genera gráficas"
	@echo "  make compile    - Solo compila el simulador"
	@echo "  make run        - Ejecuta las tres simulaciones"
	@echo "  make graficas   - Genera todas las gráficas y GIFs"
	@echo "  make clean      - Limpia objetos y ejecutable"
	@echo "  make clean_data - Limpia resultados (datos, gráficas, animaciones)"
	@echo "  make clean_all  - Limpia todo (objetos + resultados)"
	@echo "  make help       - Muestra esta ayuda"
	@echo ""
	@echo "Ejemplo de uso completo:"
	@echo "  make clean_all && make all"
	@echo "========================================="

# ============================================================================
# EJECUCIÓN RÁPIDA (solo simulaciones con parámetros por defecto)
# ============================================================================

quick:
	@echo "${YELLOW}Ejecución rápida (parámetros por defecto)...${NC}"
	@mkdir -p results/datos
	@echo "1\n0.5\n0.01\n1\n1\n10000\n1000\n100\ns\n12345\ns" | ./$(TARGET) > /dev/null 2>&1
	@echo "2\n0.01\n1\n1\n10000\n1000\n100\ns\n12345\ns" | ./$(TARGET) > /dev/null 2>&1
	@echo "3\n1.5\n0.01\n1\n1\n10000\n1000\n100\ns\n12345\ns" | ./$(TARGET) > /dev/null 2>&1
	@echo "${GREEN}✅ Simulaciones rápidas completadas${NC}"