from . import views
from django.conf import settings
from django.contrib.staticfiles.urls import static
from django.urls import path

urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('', views.inicio, name='inicio'),
    path('nosotros/', views.nosotros, name='nosotros'),
    path('productos/', views.productos, name='productos'),
    path('productos/crear/', views.crear, name='crear'),
    path('productos/editar', views.editar, name='editar'),
    path('productos/editar/<int:id>/', views.editar, name='editar'),
    path('productos/eliminar/<int:id>/', views.eliminar, name='eliminar'),
    path('productos/comprar/<int:id>/', views.comprar_producto, name='comprar'),
    
    # Rutas Compras
    path('compras/', views.compras_lista, name='compras_lista'),
    # Rutas Proveedores
    path('proveedores/', views.proveedores_lista, name='proveedores_lista'),
    path('proveedores/crear/', views.proveedores_crear, name='proveedores_crear'),
    path('proveedores/editar/<int:id>/', views.proveedores_editar, name='proveedores_editar'),
    path('proveedores/eliminar/<int:id>/', views.proveedores_eliminar, name='proveedores_eliminar'),
    
    # Rutas Servicios
    path('servicios/', views.servicios_publicos, name='servicios_publicos'),
    path('servicios/admin/', views.servicios_lista, name='servicios_lista'),
    # CRUD para servicios ofrecidos (administración)
    path('servicios/ofrecidos/', views.servicios_ofrecidos_lista, name='servicios_ofrecidos'),
    path('servicios/ofrecidos/crear/', views.servicios_ofrecidos_crear, name='servicios_ofrecidos_crear'),
    path('servicios/ofrecidos/editar/<int:id>/', views.servicios_ofrecidos_editar, name='servicios_ofrecidos_editar'),
    path('servicios/ofrecidos/eliminar/<int:id>/', views.servicios_ofrecidos_eliminar, name='servicios_ofrecidos_eliminar'),
    path('servicios/crear/', views.servicios_crear, name='servicios_crear'),
    path('servicios/agendar/', views.agendar_cita, name='agendar_cita'),
    path('servicios/agendar_admin/', views.agendar_cita_admin, name='agendar_cita_admin'),
    path('servicios/editar/<int:id>/', views.servicios_editar, name='servicios_editar'),
    path('servicios/eliminar/<int:id>/', views.servicios_eliminar, name='servicios_eliminar'),
    path('servicios/marcar-completado/<int:id>/', views.servicios_marcar_completado, name='servicios_marcar_completado'),
    
    # Rutas Estilistas (admin CRUD)
    path('estilistas/', views.estilistas_lista, name='estilistas_lista'),
    path('estilistas/crear/', views.estilistas_crear, name='estilistas_crear'),
    path('estilistas/editar/<int:id>/', views.estilistas_editar, name='estilistas_editar'),
    path('estilistas/eliminar/<int:id>/', views.estilistas_eliminar, name='estilistas_eliminar'),
    
    # Panel administrador (no usar prefijo 'admin/' para evitar conflicto con el admin de Django)
    path('panel-admin/', views.admin_panel, name='admin_panel'),
    # Registro de clientes
    path('clientes/registro/', views.cliente_registro, name='cliente_registro'),
    # CRUD Clientes (admin)
    path('clientes/', views.clientes_lista, name='clientes_lista'),
    path('clientes/crear/', views.clientes_crear, name='clientes_crear'),
    path('clientes/editar/<int:id>/', views.clientes_editar, name='clientes_editar'),
    path('clientes/eliminar/<int:id>/', views.clientes_eliminar, name='clientes_eliminar'),
    path('clientes/activar/<int:id>/', views.clientes_activar, name='clientes_activar'),
    path('clientes/suspender/<int:id>/', views.clientes_suspender, name='clientes_suspender'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
