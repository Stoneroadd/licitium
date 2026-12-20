// Espejo de app/core/regiones.py — mantener sincronizado si cambia el catálogo.
export interface Region {
  codigo: number
  nombre: string
}

export const REGIONES: Region[] = [
  { codigo: 15, nombre: 'Arica y Parinacota' },
  { codigo: 1, nombre: 'Tarapacá' },
  { codigo: 2, nombre: 'Antofagasta' },
  { codigo: 3, nombre: 'Atacama' },
  { codigo: 4, nombre: 'Coquimbo' },
  { codigo: 5, nombre: 'Valparaíso' },
  { codigo: 13, nombre: 'Metropolitana de Santiago' },
  { codigo: 6, nombre: "Libertador General Bernardo O'Higgins" },
  { codigo: 7, nombre: 'Maule' },
  { codigo: 16, nombre: 'Ñuble' },
  { codigo: 8, nombre: 'Biobío' },
  { codigo: 9, nombre: 'La Araucanía' },
  { codigo: 14, nombre: 'Los Ríos' },
  { codigo: 10, nombre: 'Los Lagos' },
  { codigo: 11, nombre: 'Aysén del General Carlos Ibáñez del Campo' },
  { codigo: 12, nombre: 'Magallanes y de la Antártica Chilena' },
]
