from django import forms
from .models import Producto, Compras
from .models import Empleado, Cliente, Servicio
from django.contrib.auth.models import User
from django import forms as django_forms



class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = '__all__'

class ComprasForm(forms.ModelForm):
    nombre_cliente = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: Juan Pérez'
        }),
        error_messages={'required': 'El nombre es obligatorio'}
    )
    email_cliente = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: correo@ejemplo.com'
        }),
        error_messages={'required': 'El correo electrónico es obligatorio'}
    )
    telefono_cliente = forms.CharField(
        max_length=20,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: 123456789'
        }),
        error_messages={'required': 'El teléfono es obligatorio'}
    )
    direccion_cliente = forms.CharField(
        required=True,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Ingresa tu dirección completa',
            'rows': 3
        }),
        error_messages={'required': 'La dirección es obligatoria'}
    )
    ciudad_cliente = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: Santiago'
        }),
        error_messages={'required': 'La ciudad es obligatoria'}
    )
    
    class Meta:
        model = Compras
        fields = ['cantidad', 'nombre_cliente', 'email_cliente', 'telefono_cliente', 'direccion_cliente', 'ciudad_cliente']
        labels = {
            'cantidad': 'Cantidad',
            'nombre_cliente': 'Nombre Completo',
            'email_cliente': 'Correo Electrónico',
            'telefono_cliente': 'Teléfono',
            'direccion_cliente': 'Dirección',
            'ciudad_cliente': 'Ciudad'
        }
        widgets = {
            'cantidad': forms.NumberInput(attrs={
                'min': 1, 
                'class': 'form-control',
                'id': 'cantidad-input',
                'placeholder': 'Ingresa la cantidad'
            }),
        }


class EmpleadoForm(forms.ModelForm):
    class Meta:
        model = Empleado
        fields = ['nombre', 'apellido', 'email', 'telefono', 'especialidad', 'experiencia_anos', 'disponibilidad', 'certificado', 'fecha_contrato', 'activo', 'cargo']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'apellido': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'especialidad': forms.TextInput(attrs={'class': 'form-control'}),
            'experiencia_anos': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'disponibilidad': forms.TextInput(attrs={'class': 'form-control'}),
            'fecha_contrato': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'certificado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'cargo': forms.TextInput(attrs={'class': 'form-control'})
        }


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['nombre', 'rut', 'email', 'telefono', 'direccion', 'ciudad']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Juan Pérez'}),
            'rut': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: 12345678-5'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '123456789'}),
            'direccion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'ciudad': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Santiago'}),
        }


class ClienteRegistrationForm(ClienteForm):
    password1 = django_forms.CharField(
        label='Contraseña',
        widget=django_forms.PasswordInput(attrs={'class':'form-control', 'required': 'required', 'autocomplete': 'new-password'}),
        required=True
    )
    password2 = django_forms.CharField(
        label='Confirmar contraseña',
        widget=django_forms.PasswordInput(attrs={'class':'form-control', 'required': 'required', 'autocomplete': 'new-password'}),
        required=True
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure key fields show HTML required attribute for client-side handling and our focus script
        if 'nombre' in self.fields:
            self.fields['nombre'].required = True
            self.fields['nombre'].widget.attrs.update({'required': 'required', 'class': 'form-control', 'placeholder': 'Ej: Juan Pérez', 'autocomplete': 'name'})
        if 'email' in self.fields:
            self.fields['email'].required = True
            self.fields['email'].widget.attrs.update({'required': 'required', 'class': 'form-control', 'placeholder': 'correo@ejemplo.com', 'autocomplete': 'email'})
        # keep telefono/direccion/ciudad optional but give consistent classes
        if 'telefono' in self.fields:
            self.fields['telefono'].widget.attrs.update({'class': 'form-control', 'placeholder': '123456789'})
        if 'direccion' in self.fields:
            self.fields['direccion'].widget.attrs.update({'class': 'form-control', 'rows': 3})
        if 'ciudad' in self.fields:
            self.fields['ciudad'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Ej: Santiago'})

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        email = cleaned.get('email')
        rut = cleaned.get('rut')
        if p1 and p2 and p1 != p2:
            raise django_forms.ValidationError('Las contraseñas no coinciden')
        if email and User.objects.filter(email=email).exists():
            raise django_forms.ValidationError('Ya existe un usuario con ese correo')
        if rut and not self.validar_rut_chileno(rut):
            raise django_forms.ValidationError('El RUT ingresado no es válido')
        return cleaned

    @staticmethod
    def validar_rut_chileno(rut):
        # Limpia el RUT
        rut = rut.replace(".", "").replace("-", "").upper()
        if len(rut) < 2:
            return False
        cuerpo = rut[:-1]
        dv = rut[-1]
        try:
            cuerpo = list(map(int, cuerpo))
        except ValueError:
            return False
        suma = 0
        multiplo = 2
        for d in reversed(cuerpo):
            suma += d * multiplo
            multiplo += 1
            if multiplo > 7:
                multiplo = 2
        res = 11 - (suma % 11)
        if res == 11:
            dv_esperado = '0'
        elif res == 10:
            dv_esperado = 'K'
        else:
            dv_esperado = str(res)
        return dv == dv_esperado


class ServicioForm(forms.ModelForm):
    class Meta:
        model = Servicio
        fields = ['nombre', 'descripcion', 'precio', 'duracion_minutos', 'imagen', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'precio': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'duracion_minutos': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'imagen': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }