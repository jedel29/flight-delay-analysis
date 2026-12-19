"""Obtención de las dos fuentes. Sin --descargar solo verifica las copias existentes."""
import argparse
import ctypes
import hashlib
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import requests

RAW = Path(__file__).resolve().parents[1] / 'data/raw'
SOURCES = {
    'flight-delays.zip': (
        'https://api.kaggle.com/v1/datasets/download/usdot/flight-delays',
        '112a41f4e1a5300f570fb0eec5ba5fd11965bcdf67be9431179bb011f3493c14'),
    'bts_2015_10.zip': (
        'https://www.transtats.bts.gov/PREZIP/'
        'On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2015_10.zip',
        '4f689e7b9e6410bcfd5ab91235e57523087e53ef4952d7261d1f164f244f08f7'),
}
CSV = ['airlines.csv', 'airports.csv', 'flights.csv']


def download(url, path):
    try:
        with requests.get(url, stream=True, timeout=(20, 120)) as response:
            response.raise_for_status()
            if response.status_code != 200:
                raise ValueError('Respuesta HTTP incompleta')
            with path.open('xb') as dest:
                for block in response.iter_content(1024**2):
                    dest.write(block)
    except requests.exceptions.SSLError:
        print('Reintento mediante TLS de Windows')
        subprocess.run(['curl.exe', '-fsSL', '--proto', '=https', '--retry', '2',
                        '--max-time', '600', '-o', str(path), url], check=True)


def verify(path, expected):
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    if digest != expected:
        raise ValueError(f'{path.name}: SHA-256 distinto. Revisar la versión de la fuente.')
    with ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError('CRC incorrecto')
    print(path.name, path.stat().st_size, digest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--descargar', action='store_true', help='Obtener los archivos ausentes')
    fetch = parser.parse_args().descargar
    ram = (ctypes.c_ulonglong * 8)(64)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ram):
        raise OSError('RAM no disponible')
    free = shutil.disk_usage(RAW.parents[1]).free
    print('RAM total/libre y disco libre (bytes)', *ram[1:3], free)
    if fetch:
        RAW.mkdir(parents=True, exist_ok=True)
    for name, (url, expected) in SOURCES.items():
        path = RAW / name
        if path.exists():
            verify(path, expected)
        elif fetch:
            if free < 2_000_000_000:
                raise OSError('Reservar 2 GB para obtener los datos')
            with TemporaryDirectory(dir=RAW) as tmp:
                candidate = Path(tmp) / name
                download(url, candidate)
                verify(candidate, expected)
                candidate.rename(path)
        else:
            raise FileNotFoundError(f'Falta {name}. Ejecutar con --descargar.')
    with ZipFile(RAW / 'flight-delays.zip') as archive:
        if sorted(archive.namelist()) != CSV:
            raise ValueError('Contenido inesperado de Kaggle')
        for name in CSV:
            path = RAW / name
            if path.resolve().parent != RAW.resolve():
                raise ValueError('Ruta no válida')
            if fetch and not path.exists():
                if shutil.disk_usage(RAW).free < archive.getinfo(name).file_size:
                    raise OSError('Espacio insuficiente para extraer el CSV')
                with TemporaryDirectory(dir=RAW) as tmp:
                    candidate = Path(tmp) / name
                    with archive.open(name) as source, candidate.open('xb') as dest:
                        shutil.copyfileobj(source, dest)
                    candidate.rename(path)
            with archive.open(name) as source, path.open('rb') as local:
                if hashlib.file_digest(source, 'sha256').digest() != hashlib.file_digest(local, 'sha256').digest():
                    raise ValueError(f'Original distinto: {name}')
            print(name, path.stat().st_size)


if __name__ == '__main__':
    main()
