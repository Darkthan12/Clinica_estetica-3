from django.contrib import admin
from .models import Producto, Proveedores, ServicioRealizado, Compras, Servicio
from .models import Empleado, Cliente
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as DefaultUserAdmin


class ProductoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'cantidad', 'precio', 'descripcion')
    search_fields = ('nombre', 'descripcion')
    list_filter = ('precio', 'cantidad')
    ordering = ('nombre',)


class ProveedoresAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'contacto', 'telefono', 'email', 'ciudad', 'fecha_registro')
    search_fields = ('nombre', 'email', 'telefono')
    list_filter = ('ciudad', 'fecha_registro')
    ordering = ('-fecha_registro',)
    readonly_fields = ('fecha_registro',)
    
    fieldsets = (
        ('Información General', {
            'fields': ('nombre', 'contacto', 'telefono', 'email')
        }),
        ('Ubicación', {
            'fields': ('direccion', 'ciudad')
        }),
        ('Registro', {
            'fields': ('fecha_registro',),
            'classes': ('collapse',)
        }),
    )


class ServicioRealizadoAdmin(admin.ModelAdmin):
    list_display = ('servicio', 'proveedor', 'producto', 'fecha_servicio', 'costo', 'estado')
    search_fields = ('servicio__nombre', 'proveedor__nombre', 'producto__nombre')
    list_filter = ('estado', 'fecha_servicio', 'proveedor')
    ordering = ('-fecha_servicio',)
    readonly_fields = ('fecha_registro',)
    
    fieldsets = (
        ('Información del Servicio', {
            'fields': ('servicio', 'proveedor', 'producto')
        }),
        ('Detalles', {
            'fields': ('fecha_servicio', 'costo', 'estado')
        }),
        ('Registro', {
            'fields': ('fecha_registro',),
            'classes': ('collapse',)
        }),
    )


class ComprasAdmin(admin.ModelAdmin):
    list_display = ('nombre_cliente', 'producto', 'cantidad', 'email_cliente', 'telefono_cliente', 'fecha_compra')
    search_fields = ('nombre_cliente', 'email_cliente', 'producto__nombre')
    list_filter = ('fecha_compra', 'ciudad_cliente')
    ordering = ('-fecha_compra',)
    readonly_fields = ('fecha_compra',)
    
    fieldsets = (
        ('Información de la Compra', {
            'fields': ('producto', 'cantidad', 'precio_unitario', 'proveedor')
        }),
        ('Datos del Cliente', {
            'fields': ('nombre_cliente', 'email_cliente', 'telefono_cliente', 'ciudad_cliente', 'direccion_cliente')
        }),
        ('Registro', {
            'fields': ('fecha_compra',),
            'classes': ('collapse',)
        }),
    )

admin.site.register(Producto, ProductoAdmin)
admin.site.register(Proveedores, ProveedoresAdmin)
admin.site.register(ServicioRealizado, ServicioRealizadoAdmin)
admin.site.register(Compras, ComprasAdmin)


class ServicioAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'precio', 'duracion_minutos', 'activo')
    search_fields = ('nombre', 'descripcion')
    list_filter = ('activo',)
    ordering = ('nombre',)


admin.site.register(Servicio, ServicioAdmin)


class EmpleadoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'apellido', 'cargo', 'especialidad', 'experiencia_anos', 'email', 'activo')
    search_fields = ('nombre', 'apellido', 'especialidad', 'email', 'cargo')
    list_filter = ('activo', 'certificado', 'cargo')
    ordering = ('nombre',)

admin.site.register(Empleado, EmpleadoAdmin)


class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'email', 'telefono', 'ciudad', 'fecha_registro')
    search_fields = ('nombre', 'email', 'telefono')
    ordering = ('-fecha_registro',)


admin.site.register(Cliente, ClienteAdmin)
try:
    admin.site.unregister(User)
except Exception:
    pass

# Registrar User con el UserAdmin por defecto (sin acciones personalizadas)
admin.site.register(User, DefaultUserAdmin)
