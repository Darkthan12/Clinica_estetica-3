from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Producto(models.Model):
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=200)
    cantidad = models.IntegerField()
    precio = models.DecimalField(max_digits=10, decimal_places=0)
    imagen = models.ImageField(upload_to='libros/', verbose_name='Imagen', null=True, blank=True)
    descripcion = models.TextField(verbose_name='Descripción', null=True, blank=True)

    def __str__(self):
        fila = 'Nombre:' + self.nombre + ' - Descripción: ' + (self.descripcion or '')
        return fila

    def delete(self, using=None, keep_parents=False):
        self.imagen.storage.delete(self.imagen.name)
        super().delete()


class Proveedores(models.Model):
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=200)
    contacto = models.CharField(max_length=100, null=True, blank=True)
    telefono = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    direccion = models.TextField(null=True, blank=True)
    ciudad = models.CharField(max_length=100, null=True, blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Proveedores'

    def __str__(self):
        return self.nombre


class Empleado(models.Model):
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100, null=True, blank=True)
    email = models.EmailField(unique=True)
    telefono = models.CharField(max_length=20, null=True, blank=True)
    especialidad = models.CharField(max_length=150, null=True, blank=True, help_text='Ej.: Corte, Color, Peinados')
    experiencia_anos = models.PositiveIntegerField(default=0)
    disponibilidad = models.CharField(max_length=100, null=True, blank=True, help_text='Horario o días disponibles')
    certificado = models.BooleanField(default=False)
    fecha_contrato = models.DateField(null=True, blank=True)
    activo = models.BooleanField(default=True)
    cargo = models.CharField(max_length=100, null=True, blank=True, help_text='Cargo o puesto del empleado')
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Empleados'

    def __str__(self):
        ap = f" {self.apellido}" if self.apellido else ''
        esp = f" - {self.especialidad}" if self.especialidad else ''
        if self.cargo:
            return f"{self.nombre}{ap} ({self.cargo}){esp}"
        return f"{self.nombre}{ap}{esp}"


class ServicioRealizado(models.Model):
    id = models.AutoField(primary_key=True)
    # Se elimina el campo descripcion
    # Hacer opcionales proveedor y producto: no son obligatorios al agendar una cita
    proveedor = models.ForeignKey(Proveedores, on_delete=models.PROTECT, null=True, blank=True, related_name='servicios')
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, null=True, blank=True, related_name='servicios')
    servicio = models.ForeignKey('Servicio', on_delete=models.PROTECT, null=False, blank=False, related_name='agendados')
    fecha_servicio = models.DateTimeField(null=False, blank=False)
    costo = models.DecimalField(max_digits=10, decimal_places=2, null=False, blank=False, default=0)
    estado = models.CharField(
        max_length=50,
        choices=[
            ('pendiente', 'Pendiente'),
            ('en_progreso', 'En Progreso'),
            ('completado', 'Completado'),
        ],
        default='pendiente'
    )
    fecha_registro = models.DateTimeField(auto_now_add=True)

    nombre_cliente = models.CharField(max_length=200, null=False, blank=False, default='')
    email_cliente = models.EmailField(null=False, blank=False, default='')
    telefono_cliente = models.CharField(max_length=20, null=False, blank=False, default='')

    estilista = models.ForeignKey('Empleado', on_delete=models.PROTECT, null=False, blank=False, related_name='servicios', default=1)

    class Meta:
        verbose_name_plural = 'Servicios Realizados'

    def __str__(self):
        return f'{self.servicio.nombre if self.servicio else ""} - {self.fecha_servicio.strftime("%d/%m/%Y")}'


class Compras(models.Model):
    id = models.AutoField(primary_key=True)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='compras')
    proveedor = models.ForeignKey(Proveedores, on_delete=models.SET_NULL, null=True, blank=True, related_name='compras')
    cantidad = models.PositiveIntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Datos del cliente
    nombre_cliente = models.CharField(max_length=200, null=True, blank=True)
    email_cliente = models.EmailField(null=True, blank=True)
    telefono_cliente = models.CharField(max_length=20, null=True, blank=True)
    direccion_cliente = models.TextField(null=True, blank=True)
    ciudad_cliente = models.CharField(max_length=100, null=True, blank=True)
    
    fecha_compra = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Compras'

    def __str__(self):
        return f'Compra de {self.nombre_cliente} - {self.cantidad} x {self.producto.nombre} el {self.fecha_compra.strftime("%d/%m/%Y")}'


class Cliente(models.Model):
    """Registro de clientes para facilitar compras y contacto."""
    id = models.AutoField(primary_key=True)
    user = models.OneToOneField(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='cliente')
    nombre = models.CharField(max_length=200)
    rut = models.CharField(max_length=12, unique=True, verbose_name='RUT')
    email = models.EmailField(null=True, blank=True)
    telefono = models.CharField(max_length=20, null=True, blank=True)
    direccion = models.TextField(null=True, blank=True)
    ciudad = models.CharField(max_length=100, null=True, blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = 'Clientes'

    def __str__(self):
        return f"{self.nombre} - {self.email or ''}"


class Servicio(models.Model):
    """Servicios que ofrece la clínica (catálogo)."""
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(null=True, blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    duracion_minutos = models.PositiveIntegerField(null=True, blank=True, help_text='Duración estimada en minutos')
    imagen = models.ImageField(upload_to='servicios/', verbose_name='Imagen', null=True, blank=True)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Servicios'

    def __str__(self):
        return f"{self.nombre} - ${self.precio}"






