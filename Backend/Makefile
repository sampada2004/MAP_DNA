CXX = g++
CXXFLAGS = -O2 -fopenmp

all: serial parallel

serial: serial_alignment.cpp common.h
	$(CXX) $(CXXFLAGS) serial_alignment.cpp -o serial_alignment.exe

parallel: parallel_alignment.cpp common.h
	$(CXX) $(CXXFLAGS) parallel_alignment.cpp -o parallel_alignment.exe

clean:
	del /Q serial_alignment.exe parallel_alignment.exe 2>nul || true
