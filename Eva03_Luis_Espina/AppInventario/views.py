from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.urls import reverse

from .models import Producto, Proveedores, ServicioRealizado, Compras, Cliente, Servicio, Empleado
from .forms import ProductoForm, ComprasForm, EmpleadoForm, ClienteForm, ClienteRegistrationForm
from django.contrib.auth.models import User
from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required

# Create your views here.
def inicio(request):
    return render(request, 'paginas/inicio.html')

def nosotros(request):
    return render(request, 'paginas/nosotros.html')   
def productos(request):
    productos = Producto.objects.all()
    return render(request, 'productos/index.html', {'productos': productos})

def comprar_producto(request, id):
    producto = Producto.objects.get(id=id)
    # Require login to purchase so we can use Cliente data
    if not request.user.is_authenticated:
        messages.error(request, 'Debes iniciar sesión para realizar una compra')
        return redirect('login')

    # try to get associated cliente info
    cliente = None
    try:
        cliente = request.user.cliente
    except Exception:
        cliente = None

    if request.method == 'POST':
        formulario = ComprasForm(request.POST)
        # Server-side: si no hay stock, informar y re-renderizar el formulario
        if producto.cantidad <= 0:
            messages.error(request, 'No hay stock disponible para este producto. No es posible realizar la compra.')
            return render(request, 'productos/compra_form.html', {'producto': producto, 'formulario': formulario})
        if formulario.is_valid():
            compra = formulario.save(commit=False)
            compra.producto = producto
            compra.precio_unitario = producto.precio

            # If we have an associated Cliente, override/save cliente data
            if cliente:
                compra.nombre_cliente = cliente.nombre
                compra.email_cliente = cliente.email
                compra.telefono_cliente = cliente.telefono

            # Validar que hay stock suficiente
            if compra.cantidad > producto.cantidad:
                messages.error(request, f'Stock insuficiente. Disponibles: {producto.cantidad} unidades')
                return render(request, 'productos/compra_form.html', {'producto': producto, 'formulario': formulario})

            # Descontar del stock
            producto.cantidad -= compra.cantidad
            producto.save()

            # Guardar la compra
            compra.save()
            messages.success(request, f'¡Compra realizada exitosamente! Cantidad: {compra.cantidad}')
            return render(request, 'productos/compra_exitosa.html', {'producto': producto, 'compra': compra})
        else:
            # Form invalid: build a prominent missing/invalid fields message similar to agendar
            missing = []
            # collect field errors
            for field, errors in formulario.errors.items():
                # skip non-field errors for now
                if field == '__all__':
                    continue
                # map field names to user-friendly labels
                mapping = {
                    'cantidad': 'cantidad',
                    'nombre_cliente': 'nombre',
                    'email_cliente': 'email',
                    'telefono_cliente': 'teléfono',
                    'direccion_cliente': 'dirección',
                    'ciudad_cliente': 'ciudad'
                }
                pretty = mapping.get(field, field)
                missing.append(pretty)
            # include non-field errors
            non_field = formulario.non_field_errors()
            if non_field:
                for nf in non_field:
                    missing.append(nf)

            if missing:
                messages.error(request, 'Faltan o son inválidos los campos: ' + ', '.join(missing))
            else:
                messages.error(request, 'Hay errores en el formulario. Revisa los campos.')
            return render(request, 'productos/compra_form.html', {'producto': producto, 'formulario': formulario})
    else:
        # prefill form with cliente data if available
        if cliente:
            initial = {
                'nombre_cliente': cliente.nombre,
                'email_cliente': cliente.email,
                'telefono_cliente': cliente.telefono,
            }
            formulario = ComprasForm(initial=initial)
        else:
            formulario = ComprasForm()

    return render(request, 'productos/compra_form.html', {'producto': producto, 'formulario': formulario})


def user_login(request):
    if request.method == 'POST':
        # Prefer the 'real_' fields (our real inputs). Fallback to legacy names if needed.
        username = request.POST.get('real_username') or request.POST.get('username')
        password = request.POST.get('real_password') or request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            if not user.is_active:
                messages.error(request, 'Cuenta suspendida o inactiva. Por favor, ponte en contacto con la administración.')
                return render(request, 'registration/login.html')
            login(request, user)
            return redirect('inicio')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos')
    return render(request, 'registration/login.html')

def user_logout(request):
    logout(request)
    return redirect('inicio')

@login_required(login_url='login')
def crear(request): 
    formulario = ProductoForm(request.POST or None, request.FILES or None)
    if formulario.is_valid():
        formulario.save()
        return redirect('productos')
    return render(request, 'productos/crear.html', {'formulario': formulario})

@login_required(login_url='login')
def editar(request, id):
    producto = Producto.objects.get(id=id)
    formulario = ProductoForm(request.POST or None, request.FILES or None, instance=producto)
    if formulario.is_valid() and request.POST:
        formulario.save()
        return redirect('productos')
    return render(request, 'productos/editar.html', {'formulario': formulario})

@login_required(login_url='login')
def eliminar(request, id):
    producto = Producto.objects.get(id=id)
    producto.delete()
    return redirect('productos')


# ========== CRUD PROVEEDORES ==========

@login_required(login_url='login')
def proveedores_lista(request):
    proveedores = Proveedores.objects.all()
    return render(request, 'proveedores/index.html', {'proveedores': proveedores})

@login_required(login_url='login')
def proveedores_crear(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        contacto = request.POST.get('contacto')
        telefono = request.POST.get('telefono')
        email = request.POST.get('email')
        direccion = request.POST.get('direccion')
        ciudad = request.POST.get('ciudad')
        
        proveedor = Proveedores(
            nombre=nombre,
            contacto=contacto,
            telefono=telefono,
            email=email,
            direccion=direccion,
            ciudad=ciudad
        )
        proveedor.save()
        messages.success(request, 'Proveedor creado exitosamente')
        return redirect('proveedores_lista')
    return render(request, 'proveedores/crear.html')

@login_required(login_url='login')
def proveedores_editar(request, id):
    proveedor = Proveedores.objects.get(id=id)
    if request.method == 'POST':
        proveedor.nombre = request.POST.get('nombre')
        proveedor.contacto = request.POST.get('contacto')
        proveedor.telefono = request.POST.get('telefono')
        proveedor.email = request.POST.get('email')
        proveedor.direccion = request.POST.get('direccion')
        proveedor.ciudad = request.POST.get('ciudad')
        proveedor.save()
        messages.success(request, 'Proveedor actualizado exitosamente')
        return redirect('proveedores_lista')
    return render(request, 'proveedores/editar.html', {'proveedor': proveedor})

@login_required(login_url='login')
def proveedores_eliminar(request, id):
    proveedor = Proveedores.objects.get(id=id)
    proveedor.delete()
    messages.success(request, 'Proveedor eliminado exitosamente')
    return redirect('proveedores_lista')


# ========== CRUD EMPLEADOS (ADMIN) ==========

@login_required(login_url='login')
def estilistas_lista(request):
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')
    estilistas = Empleado.objects.all()
    return render(request, 'estilistas/index.html', {'estilistas': estilistas})


@login_required(login_url='login')
def estilistas_crear(request):
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')
    if request.method == 'POST':
        formulario = EmpleadoForm(request.POST)
        if formulario.is_valid():
            formulario.save()
            messages.success(request, 'Empleado creado exitosamente')
            return redirect('estilistas_lista')
    else:
        formulario = EmpleadoForm()
    return render(request, 'estilistas/crear.html', {'formulario': formulario})


@login_required(login_url='login')
def estilistas_editar(request, id):
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')
    estilista = Empleado.objects.get(id=id)
    if request.method == 'POST':
        formulario = EmpleadoForm(request.POST, instance=estilista)
        if formulario.is_valid():
            formulario.save()
            messages.success(request, 'Empleado actualizado exitosamente')
            return redirect('estilistas_lista')
    else:
        formulario = EmpleadoForm(instance=estilista)
    return render(request, 'estilistas/editar.html', {'formulario': formulario, 'estilista': estilista})


@login_required(login_url='login')
def estilistas_eliminar(request, id):
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')
    estilista = Empleado.objects.get(id=id)
    estilista.delete()
    messages.success(request, 'Empleado eliminado exitosamente')
    return redirect('estilistas_lista')





@login_required(login_url='login')
def admin_panel(request):
    """Panel de gestión centralizado para administradores (solo staff)."""
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')

    # Añadir conteo de clientes activos/inactivos para mostrar en el panel
    activos = Cliente.objects.filter(activo=True).count()
    inactivos = Cliente.objects.filter(activo=False).count()
    return render(request, 'paginas/admin_panel.html', {'clientes_activos': activos, 'clientes_inactivos': inactivos})


# ========== CRUD CLIENTES (ADMIN) ==========


@login_required(login_url='login')
def clientes_lista(request):
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')
    clientes = Cliente.objects.all().order_by('-fecha_registro')
    return render(request, 'clientes/index.html', {'clientes': clientes})


@login_required(login_url='login')
def clientes_crear(request):
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente creado exitosamente')
            return redirect('clientes_lista')
    else:
        form = ClienteForm()
    return render(request, 'clientes/crear.html', {'formulario': form, 'show_password': False})


@login_required(login_url='login')
def clientes_editar(request, id):
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')
    cliente = Cliente.objects.get(id=id)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente actualizado exitosamente')
            return redirect('clientes_lista')
    else:
        form = ClienteForm(instance=cliente)
    return render(request, 'clientes/editar.html', {'formulario': form, 'cliente': cliente})


@login_required(login_url='login')
def clientes_eliminar(request, id):
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')
    cliente = Cliente.objects.get(id=id)
    # Eliminar el usuario asociado si existe
    user = cliente.user if hasattr(cliente, 'user') else None
    cliente.delete()
    if user:
        user.delete()
    messages.success(request, 'Cliente y usuario asociado eliminados exitosamente')
    return redirect('clientes_lista')


@login_required(login_url='login')
def clientes_activar(request, id):
    """Activa un cliente: marca `activo=True` y habilita el `User` relacionado."""
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')
    if request.method != 'POST':
        messages.error(request, 'Método no permitido')
        return redirect('clientes_lista')
    try:
        cliente = Cliente.objects.get(id=id)
    except Cliente.DoesNotExist:
        messages.error(request, 'Cliente no encontrado')
        return redirect('clientes_lista')

    cliente.activo = True
    cliente.save()
    # también activar usuario asociado si existe
    try:
        if cliente.user:
            cliente.user.is_active = True
            cliente.user.save()
    except Exception:
        pass

    messages.success(request, f'Cliente {cliente.nombre} activado.')
    return redirect('clientes_lista')


@login_required(login_url='login')
def clientes_suspender(request, id):
    """Suspende un cliente: marca `activo=False` y deshabilita el `User` relacionado."""
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')
    if request.method != 'POST':
        messages.error(request, 'Método no permitido')
        return redirect('clientes_lista')
    try:
        cliente = Cliente.objects.get(id=id)
    except Cliente.DoesNotExist:
        messages.error(request, 'Cliente no encontrado')
        return redirect('clientes_lista')

    cliente.activo = False
    cliente.save()
    # también desactivar usuario asociado si existe
    try:
        if cliente.user:
            cliente.user.is_active = False
            cliente.user.save()
    except Exception:
        pass

    messages.success(request, f'Cliente {cliente.nombre} suspendido.')
    return redirect('clientes_lista')


def cliente_registro(request):
    """Registro público de clientes para guardar datos de contacto y dirección."""
    if request.method == 'POST':
        form = ClienteRegistrationForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            pw = cd.get('password1')
            email = cd.get('email') or ''
            # create a User; use email as username when available
            username = email if email else cd.get('nombre')
            # ensure unique username
            base_username = username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1

            user = User.objects.create_user(username=username, password=pw, email=email, first_name=cd.get('nombre'))
            # create Cliente linked to user
            cliente = Cliente.objects.create(
                user=user,
                nombre=cd.get('nombre'),
                rut=cd.get('rut'),
                email=cd.get('email'),
                telefono=cd.get('telefono'),
                direccion=cd.get('direccion'),
                ciudad=cd.get('ciudad')
            )
            # auto-login
            auth_login(request, user)
            messages.success(request, 'Registro completado. Has sido autenticado.')
            return redirect('inicio')
        else:
            # Form invalid: build a friendly missing-fields message and show it prominently
            missing = []
            for field, errors in form.errors.items():
                missing.append(field)
            if missing:
                # Map internal field names to user-friendly labels
                labels = {
                    'nombre': 'nombre',
                    'email': 'email',
                    'password1': 'contraseña',
                    'password2': 'confirmación de contraseña',
                    'telefono': 'teléfono',
                    'direccion': 'dirección',
                    'ciudad': 'ciudad'
                }
                pretty = [labels.get(m, m) for m in missing]
                messages.error(request, 'Faltan o son inválidos los campos: ' + ', '.join(pretty))
    else:
        form = ClienteRegistrationForm()
    return render(request, 'clientes/crear.html', {'formulario': form, 'show_password': True})


# ========== SERVICIOS PÚBLICOS (SIN LOGIN) ==========

def servicios_publicos(request):
    """Vista pública para mostrar servicios ofrecidos por la clínica de forma informativa."""
    # Leer servicios desde la base de datos si existen (muestra solo activos)
    # Servicio ya importado a nivel de módulo
    qs = Servicio.objects.filter(activo=True).order_by('nombre')
    servicios_info = []
    for s in qs:
        servicios_info.append({
            'id': s.id,
            'nombre': s.nombre,
            'descripcion': s.descripcion or '',
            'precio': s.precio,
            'duracion_minutos': s.duracion_minutos,
            'imagen': s.imagen.url if s.imagen else None,
            'icono': 'fa-concierge-bell',
            'color': 'primary',
            'detalle': ''
        })

    # Si no hay servicios en BD, mostrar la lista informativa por defecto
    if not servicios_info:
        servicios_info = [
            {'id': 1, 'titulo': 'Rejuvenecimiento Facial', 'descripcion': 'Restaura la juventud de tu piel con nuestros tratamientos faciales avanzados. Utilizamos técnicas modernas para eliminar arrugas y líneas de expresión.', 'icono': 'fa-spa', 'color': 'primary', 'detalle': 'Con profesionales certificados', 'precio': 0, 'duracion_minutos': None},
            {'id': 2, 'titulo': 'Depilación Láser', 'descripcion': 'Elimina vello permanentemente con tecnología láser de última generación. Resultados duraderos, piel suave y sin irritación.', 'icono': 'fa-bolt', 'color': 'success', 'detalle': 'Tratamiento indoloro y efectivo', 'precio': 0, 'duracion_minutos': None},
            {'id': 3, 'titulo': 'Tratamientos Corporales', 'descripcion': 'Moldea y define tu figura con nuestros tratamientos corporales efectivos. Reduce medidas y mejora la elasticidad de tu piel.', 'icono': 'fa-heartbeat', 'color': 'danger', 'detalle': 'Resultados visibles en poco tiempo', 'precio': 0, 'duracion_minutos': None},
            {'id': 4, 'titulo': 'Aumento de Labios', 'descripcion': 'Potencia tu sonrisa con nuestros tratamientos de aumento de labios. Resultados naturales y proporcionales con materiales de calidad premium.', 'icono': 'fa-lips', 'color': 'info', 'detalle': 'Resultados naturales garantizados', 'precio': 0, 'duracion_minutos': None},
            {'id': 5, 'titulo': 'Tratamiento de Ojeras', 'descripcion': 'Elimina las ojeras y bolsas bajo los ojos. Recupera una mirada fresca y descansada con nuestros tratamientos especializados.', 'icono': 'fa-eye', 'color': 'warning', 'detalle': 'Rejuvenecimiento del contorno de ojos', 'precio': 0, 'duracion_minutos': None},
            {'id': 6, 'titulo': 'Peeling Químico', 'descripcion': 'Exfoliación profunda que renueva tu piel. Elimina manchas, cicatrices y mejora la textura general de tu rostro.', 'icono': 'fa-gem', 'color': 'secondary', 'detalle': 'Renovación celular efectiva', 'precio': 0, 'duracion_minutos': None},
        ]

    return render(request, 'servicios/publicos.html', {'servicios': servicios_info})


# ========== CRUD SERVICIOS REALIZADOS ==========

@login_required(login_url='login')
def servicios_lista(request):
    # Permiten ver la lista: solo staff (admin)
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')

    servicios = ServicioRealizado.objects.all()
    return render(request, 'servicios/index.html', {'servicios': servicios})


# ========== CRUD SERVICIOS OFRECIDOS (ADMIN) ==========


@login_required(login_url='login')
def servicios_ofrecidos_lista(request):
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')
    # Servicio ya importado a nivel de módulo
    servicios = Servicio.objects.all().order_by('nombre')
    return render(request, 'servicios/ofrecidos_index.html', {'servicios': servicios})


@login_required(login_url='login')
def servicios_ofrecidos_crear(request):
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')
    from .forms import ServicioForm
    if request.method == 'POST':
        form = ServicioForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Servicio creado correctamente')
            return redirect('servicios_ofrecidos')
    else:
        form = ServicioForm()
    return render(request, 'servicios/ofrecidos_crear.html', {'formulario': form})


@login_required(login_url='login')
def servicios_ofrecidos_editar(request, id):
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')
    # Servicio ya importado a nivel de módulo
    from .forms import ServicioForm
    servicio = Servicio.objects.get(id=id)
    if request.method == 'POST':
        form = ServicioForm(request.POST, instance=servicio)
        if form.is_valid():
            form.save()
            messages.success(request, 'Servicio actualizado correctamente')
            return redirect('servicios_ofrecidos')
    else:
        form = ServicioForm(instance=servicio)
    return render(request, 'servicios/ofrecidos_editar.html', {'formulario': form, 'servicio': servicio})


@login_required(login_url='login')
def servicios_ofrecidos_eliminar(request, id):
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')
    servicio = Servicio.objects.get(id=id)
    servicio.delete()
    messages.success(request, 'Servicio eliminado correctamente')
    return redirect('servicios_ofrecidos')

@login_required(login_url='login')
def servicios_crear(request):
    # Solo administradores pueden crear servicios desde el panel
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')

    if request.method == 'POST':
        descripcion = request.POST.get('descripcion') or ''
        proveedor_id = request.POST.get('proveedor') or ''
        producto_id = request.POST.get('producto') or ''
        servicio_id = request.POST.get('servicio') or ''
        empleado_id = request.POST.get('empleado') or ''
        nombre_cliente = request.POST.get('nombre_cliente') or ''
        email_cliente = request.POST.get('email_cliente') or ''
        telefono_cliente = request.POST.get('telefono_cliente') or ''
        fecha_servicio = request.POST.get('fecha_servicio') or ''
        costo = request.POST.get('costo') or ''
        estado = request.POST.get('estado') or 'pendiente'

        # Ya no se requiere descripción ni proveedor/producto obligatoriamente.
        # Si proveedor/producto vienen vacíos, se guardará la cita sin esos FKs (ahora son opcionales).

        # Resolver proveedor/producto sólo si vienen valores numéricos válidos
        proveedor = None
        if proveedor_id and proveedor_id.strip() != '':
            try:
                proveedor = Proveedores.objects.get(id=int(proveedor_id))
            except (Proveedores.DoesNotExist, ValueError):
                messages.error(request, 'Proveedor seleccionado no válido')
                proveedores = Proveedores.objects.all()
                productos = Producto.objects.all()
                return render(request, 'servicios/crear.html', {
                    'proveedores': proveedores,
                    'productos': productos
                })

        producto = None
        if producto_id and str(producto_id).strip() != '':
            try:
                producto = Producto.objects.get(id=int(producto_id))
            except (Producto.DoesNotExist, ValueError):
                messages.error(request, 'Producto seleccionado no válido')
                proveedores = Proveedores.objects.all()
                productos = Producto.objects.all()
                return render(request, 'servicios/crear.html', {
                    'proveedores': proveedores,
                    'productos': productos
                })

        # Resolver servicio catálogo si fue enviado
        servicio_obj = None
        if servicio_id and str(servicio_id).strip() != '':
            # Servicio ya importado a nivel de módulo
            try:
                servicio_obj = Servicio.objects.get(id=int(servicio_id))
            except (Servicio.DoesNotExist, ValueError):
                messages.error(request, 'Servicio seleccionado no válido')
                proveedores = Proveedores.objects.all()
                productos = Producto.objects.all()
                servicios = Servicio.objects.filter(activo=True)
                empleados = Empleado.objects.filter(activo=True)
                return render(request, 'servicios/crear.html', {
                    'proveedores': proveedores,
                    'productos': productos,
                    'servicios': servicios,
                    'empleados': empleados
                })

        # Fecha: asignar sólo si existe (evitar cadena vacía en DateTimeField)
        fecha_val = None
        if fecha_servicio and str(fecha_servicio).strip() != '':
            fecha_val = fecha_servicio

        # Costo: validar número si fue entregado
        costo_val = None
        if costo and str(costo).strip() != '':
            try:
                costo_val = float(costo)
            except ValueError:
                messages.error(request, 'Costo inválido. Debe ser un número.')
                proveedores = Proveedores.objects.all()
                productos = Producto.objects.all()
                return render(request, 'servicios/crear.html', {
                    'proveedores': proveedores,
                    'productos': productos
                })
        # Validación básica de campos obligatorios del formulario admin
        missing = []
        if not nombre_cliente or nombre_cliente.strip() == '':
            missing.append('nombre')
        if not email_cliente or email_cliente.strip() == '':
            missing.append('email')
        if not servicio_id or servicio_id.strip() == '':
            missing.append('servicio')
        if not empleado_id or empleado_id.strip() == '':
            missing.append('estilista')
        if not fecha_servicio or fecha_servicio.strip() == '':
            missing.append('fecha y hora')
        if missing:
            messages.error(request, 'Faltan datos por ingresar: ' + ', '.join(missing))
            proveedores = Proveedores.objects.all()
            productos = Producto.objects.all()
            servicios = Servicio.objects.filter(activo=True)
            empleados = Empleado.objects.filter(activo=True)
            return render(request, 'servicios/crear.html', {
                'proveedores': proveedores,
                'productos': productos,
                'servicios': servicios,
                'empleados': empleados
            })

        servicio_kwargs = {
            'fecha_servicio': fecha_val,
            'costo': costo_val,
            'estado': estado,
            'nombre_cliente': nombre_cliente,
            'email_cliente': email_cliente,
            'telefono_cliente': telefono_cliente
        }
        if proveedor is not None:
            servicio_kwargs['proveedor'] = proveedor
        if producto is not None:
            servicio_kwargs['producto'] = producto
        if servicio_obj is not None:
            servicio_kwargs['servicio'] = servicio_obj
        # Resolver y asignar estilista (empleado) si viene
        if empleado_id and str(empleado_id).strip() != '':
            try:
                estilista_obj = Empleado.objects.get(id=int(empleado_id))
                servicio_kwargs['estilista'] = estilista_obj
            except (Empleado.DoesNotExist, ValueError):
                messages.error(request, 'Estilista seleccionado no válido')
                proveedores = Proveedores.objects.all()
                productos = Producto.objects.all()
                servicios = Servicio.objects.filter(activo=True)
                empleados = Empleado.objects.filter(activo=True)
                return render(request, 'servicios/crear.html', {
                    'proveedores': proveedores,
                    'productos': productos,
                    'servicios': servicios,
                    'empleados': empleados
                })

        servicio = ServicioRealizado(**servicio_kwargs)
        servicio.save()
        messages.success(request, 'Servicio creado exitosamente')
        return redirect('servicios_lista')
    
    proveedores = Proveedores.objects.all()
    productos = Producto.objects.all()
    servicios = Servicio.objects.filter(activo=True)
    empleados = Empleado.objects.filter(activo=True)
    return render(request, 'servicios/crear.html', {
        'proveedores': proveedores,
        'productos': productos,
        'servicios': servicios,
        'empleados': empleados
    })


@login_required(login_url='login')
def agendar_cita(request):
    """Vista para que un cliente autenticado agende una cita y elija un empleado."""
    if request.method == 'POST':
        # No se toma descripción libre del cliente; se usará el nombre del servicio seleccionado
        empleado_id = request.POST.get('empleado')
        servicio_id = request.POST.get('servicio')
        fecha_servicio = request.POST.get('fecha_servicio')
        costo = request.POST.get('costo') or 0
        nombre_cliente_post = request.POST.get('nombre_cliente')
        email_cliente_post = request.POST.get('email_cliente')

        # Validación: campos obligatorios
        missing = []
        if not nombre_cliente_post or nombre_cliente_post.strip() == '':
            missing.append('nombre')
        if not email_cliente_post or email_cliente_post.strip() == '':
            missing.append('email')
        if not servicio_id or servicio_id.strip() == '':
            missing.append('servicio')
        if not empleado_id or empleado_id.strip() == '':
            missing.append('estilista')
        if not fecha_servicio or fecha_servicio.strip() == '':
            missing.append('fecha y hora')

        if missing:
            messages.error(request, 'Faltan datos por ingresar: ' + ', '.join(missing))
            empleados = Empleado.objects.filter(activo=True, cargo__icontains='estilista').order_by('nombre')
            servicios = Servicio.objects.filter(activo=True).order_by('nombre')
            cliente_prefill = None
            try:
                cliente_prefill = request.user.cliente
            except Exception:
                cliente_prefill = None
            return render(request, 'servicios/agendar.html', {
                'empleados': empleados,
                'cliente': cliente_prefill,
                'servicios': servicios,
            })
        # Validación servidor: evitar pasar cadena vacía a DateTimeField
        if not fecha_servicio or fecha_servicio.strip() == '':
            messages.error(request, 'Debes seleccionar fecha y hora para la cita')
            # Re-renderizar el formulario con los mismos empleados/servicios para corregir
            empleados = Empleado.objects.filter(activo=True, cargo__icontains='estilista').order_by('nombre')
            servicios = Servicio.objects.filter(activo=True).order_by('nombre')
            cliente_prefill = None
            try:
                cliente_prefill = request.user.cliente
            except Exception:
                cliente_prefill = None
            return render(request, 'servicios/agendar.html', {
                'empleados': empleados,
                'cliente': cliente_prefill,
                'servicios': servicios,
            })
        # Preferir datos del cliente autenticado
        nombre_cliente = request.POST.get('nombre_cliente')
        email_cliente = request.POST.get('email_cliente')
        telefono_cliente = request.POST.get('telefono_cliente')
        try:
            cliente = request.user.cliente
            if cliente:
                nombre_cliente = cliente.nombre or nombre_cliente
                email_cliente = cliente.email or email_cliente
                telefono_cliente = cliente.telefono or telefono_cliente
        except Exception:
            cliente = None

        empleado = None
        if empleado_id:
            try:
                empleado = Empleado.objects.get(id=empleado_id)
            except Empleado.DoesNotExist:
                empleado = None

        # servicio seleccionado del catálogo
        servicio_obj = None
        if servicio_id:
            # Servicio ya importado a nivel de módulo
            try:
                servicio_obj = Servicio.objects.get(id=servicio_id)
                # si hay, usar su precio por defecto
                costo = servicio_obj.precio
            except Servicio.DoesNotExist:
                servicio_obj = None

        # Crear servicio con proveedor/producto omitidos para dejar que el modelo aplique
        # su valor por defecto (evita asignar explícitamente None a FK no nulos)
        servicio_kwargs = {
            'fecha_servicio': fecha_servicio,
            'costo': costo,
            'estado': 'pendiente',
            'nombre_cliente': nombre_cliente,
            'email_cliente': email_cliente,
            'telefono_cliente': telefono_cliente,
            'estilista': empleado,
            'servicio': servicio_obj
        }
        servicio = ServicioRealizado(**servicio_kwargs)
        # Intentar guardar y capturar errores de base de datos (p. ej. migraciones faltantes)
        try:
            servicio.save()
        except Exception as e:
            from django.db import OperationalError
            if isinstance(e, OperationalError) or 'no such column' in str(e).lower() or 'no such table' in str(e).lower():
                messages.error(request, 'Error de base de datos: parece faltar una migración. Ejecuta `python manage.py makemigrations` y `python manage.py migrate` y vuelve a intentar.')
                empleados = Empleado.objects.filter(activo=True, cargo__icontains='estilista').order_by('nombre')
                servicios = Servicio.objects.filter(activo=True).order_by('nombre')
                cliente_prefill = None
                try:
                    cliente_prefill = request.user.cliente
                except Exception:
                    cliente_prefill = None
                return render(request, 'servicios/agendar.html', {
                    'empleados': empleados,
                    'cliente': cliente_prefill,
                    'servicios': servicios,
                })
            # re-raise unexpected exceptions
            raise
        messages.success(request, 'Cita agendada correctamente. Nos contactaremos contigo pronto.')
        return redirect('inicio')

    # GET: mostrar formulario con empleados disponibles
    # Mostrar solo empleados activos cuyo cargo contenga 'estilista'
    empleados = Empleado.objects.filter(activo=True, cargo__icontains='estilista').order_by('nombre')
    # Pasar servicios activos del catálogo para que el cliente pueda seleccionar uno
    servicios = Servicio.objects.filter(activo=True).order_by('nombre')
    # pasar datos del cliente para prefill
    cliente = None
    try:
        cliente = request.user.cliente
    except Exception:
        cliente = None
    return render(request, 'servicios/agendar.html', {'empleados': empleados, 'cliente': cliente, 'servicios': servicios})


@login_required(login_url='login')
def agendar_cita_admin(request):
    """Vista para que el admin agende una cita manualmente (ingresa datos del cliente)."""
    # Solo staff puede usar esta vista
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')

    if request.method == 'POST':
        empleado_id = request.POST.get('empleado')
        servicio_id = request.POST.get('servicio')
        fecha_servicio = request.POST.get('fecha_servicio')
        costo = request.POST.get('costo') or 0
        nombre_cliente = request.POST.get('nombre_cliente')
        email_cliente = request.POST.get('email_cliente')
        telefono_cliente = request.POST.get('telefono_cliente')

        # Validación obligatoria igual que cliente
        missing = []
        if not nombre_cliente or nombre_cliente.strip() == '':
            missing.append('nombre')
        if not email_cliente or email_cliente.strip() == '':
            missing.append('email')
        if not servicio_id or servicio_id.strip() == '':
            missing.append('servicio')
        if not empleado_id or empleado_id.strip() == '':
            missing.append('estilista')
        if not fecha_servicio or fecha_servicio.strip() == '':
            missing.append('fecha y hora')
        if missing:
            messages.error(request, 'Faltan datos por ingresar: ' + ', '.join(missing))
            empleados = Empleado.objects.filter(activo=True, cargo__icontains='estilista').order_by('nombre')
            servicios = Servicio.objects.filter(activo=True).order_by('nombre')
            return render(request, 'servicios/agendar.html', {
                'empleados': empleados,
                'cliente': None,
                'servicios': servicios,
                'admin_mode': True
            })

        # Resolver empleado
        empleado = None
        if empleado_id and empleado_id.strip() != '':
            try:
                empleado = Empleado.objects.get(id=int(empleado_id))
            except (Empleado.DoesNotExist, ValueError):
                empleado = None

        # Resolver servicio catálogo
        servicio_obj = None
        if servicio_id and servicio_id.strip() != '':
            try:
                servicio_obj = Servicio.objects.get(id=int(servicio_id))
                costo = servicio_obj.precio
            except (Servicio.DoesNotExist, ValueError):
                servicio_obj = None

        estado_post = request.POST.get('estado') or 'pendiente'
        try:
            costo_val = float(costo)
        except Exception:
            costo_val = servicio_obj.precio if servicio_obj else None
        servicio_kwargs = {
            'fecha_servicio': fecha_servicio if fecha_servicio and str(fecha_servicio).strip() != '' else None,
            'costo': costo_val,
            'estado': estado_post,
            'nombre_cliente': nombre_cliente,
            'email_cliente': email_cliente,
            'telefono_cliente': telefono_cliente,
            'estilista': empleado,
            'servicio': servicio_obj
        }
        servicio = ServicioRealizado(**servicio_kwargs)
        servicio.save()
        messages.success(request, 'Cita agendada correctamente (registro manual por admin).')
        return redirect('servicios_lista')

    # GET
    empleados = Empleado.objects.filter(activo=True, cargo__icontains='estilista').order_by('nombre')
    servicios = Servicio.objects.filter(activo=True).order_by('nombre')
    return render(request, 'servicios/agendar.html', {'empleados': empleados, 'cliente': None, 'servicios': servicios, 'admin_mode': True})

@login_required(login_url='login')
def servicios_editar(request, id):
    servicio = ServicioRealizado.objects.get(id=id)

    # Permitir editar solo a staff (admin)
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')

    if request.method == 'POST':
        proveedor_id = request.POST.get('proveedor')
        producto_id = request.POST.get('producto')
        servicio_id = request.POST.get('servicio')
        fecha_post = request.POST.get('fecha_servicio')
        estado_post = request.POST.get('estado')
        nombre_cliente = request.POST.get('nombre_cliente')
        email_cliente = request.POST.get('email_cliente')
        telefono_cliente = request.POST.get('telefono_cliente')
        empleado_id = request.POST.get('empleado')

        # Validación obligatoria
        missing = []
        if not nombre_cliente or nombre_cliente.strip() == '':
            missing.append('nombre')
        if not email_cliente or email_cliente.strip() == '':
            missing.append('email')
        if not servicio_id or servicio_id.strip() == '':
            missing.append('servicio')
        if not empleado_id or empleado_id.strip() == '':
            missing.append('estilista')
        if not fecha_post or fecha_post.strip() == '':
            missing.append('fecha y hora')
        if missing:
            messages.error(request, 'Faltan datos por ingresar: ' + ', '.join(missing))
            empleados = Empleado.objects.filter(activo=True, cargo__icontains='estilista').order_by('nombre')
            servicios = Servicio.objects.filter(activo=True).order_by('nombre')
            clientes = Cliente.objects.all().order_by('nombre')
            return render(request, 'servicios/editar.html', {
                'servicio': servicio,
                'empleados': empleados,
                'servicios': servicios,
                'clientes': clientes,
                'admin_mode': True
            })

        # Actualizar campos
        if proveedor_id and proveedor_id.strip() != '':
            servicio.proveedor = Proveedores.objects.get(id=proveedor_id)
        # If no proveedor_id provided, keep the existing proveedor (ahora opcional)
        if producto_id and str(producto_id).strip() != '':
            servicio.producto = Producto.objects.get(id=producto_id)
        # If no producto_id provided, keep the existing producto (ahora opcional)
        servicio.fecha_servicio = fecha_post
        servicio.estado = estado_post
        servicio.nombre_cliente = nombre_cliente
        servicio.email_cliente = email_cliente
        servicio.telefono_cliente = telefono_cliente
        if empleado_id:
            try:
                servicio.estilista = Empleado.objects.get(id=empleado_id)
            except Empleado.DoesNotExist:
                servicio.estilista = None
        # Actualizar servicio y costo
        if servicio_id:
            try:
                servicio_obj = Servicio.objects.get(id=servicio_id)
                servicio.servicio = servicio_obj
                servicio.costo = servicio_obj.precio
            except Servicio.DoesNotExist:
                servicio.servicio = None
                servicio.costo = 0
        servicio.save()
        messages.success(request, 'Servicio actualizado exitosamente')
        return redirect('servicios_lista')

    empleados = Empleado.objects.filter(activo=True, cargo__icontains='estilista').order_by('nombre')
    servicios = Servicio.objects.filter(activo=True).order_by('nombre')
    clientes = Cliente.objects.all().order_by('nombre')
    return render(request, 'servicios/editar.html', {
        'servicio': servicio,
        'empleados': empleados,
        'servicios': servicios,
        'clientes': clientes,
        'admin_mode': True
    })

@login_required(login_url='login')
def servicios_eliminar(request, id):
    # Solo administradores pueden eliminar
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')

    servicio = ServicioRealizado.objects.get(id=id)
    servicio.delete()
    messages.success(request, 'Servicio eliminado exitosamente')
    return redirect('servicios_lista')


@login_required(login_url='login')
def servicios_marcar_completado(request, id):
    """Marca una cita como 'completado' (solo staff)."""
    if not request.user.is_staff:
        messages.error(request, 'Acceso denegado')
        return redirect('inicio')

    try:
        servicio = ServicioRealizado.objects.get(id=id)
    except ServicioRealizado.DoesNotExist:
        messages.error(request, 'Cita no encontrada')
        return redirect('servicios_lista')

    servicio.estado = 'completado'
    servicio.save()
    messages.success(request, f'Cita {servicio.id} marcada como completada')
    return redirect('servicios_lista')


# ========== COMPRAS ==========

@login_required(login_url='login')
def compras_lista(request):
    compras = Compras.objects.all().order_by('-fecha_compra')
    
    # Calcular total por compra
    for compra in compras:
        compra.total = compra.cantidad * compra.precio_unitario
    
    # Estadísticas
    total_compras = compras.count()
    total_ingresos = sum(compra.total for compra in compras)
    
    context = {
        'compras': compras,
        'total_compras': total_compras,
        'total_ingresos': total_ingresos
    }
    return render(request, 'compras/lista.html', context)