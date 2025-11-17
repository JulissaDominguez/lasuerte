from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from datetime import date
from django.contrib.auth.forms import AuthenticationForm
from .models import Cliente, EventoSorteo, Apuesta, Premio, Sorteo
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


from django.http import HttpResponse
from django.template.loader import render_to_string
# si quieres usar wkhtmltopdf
# o usa xhtml2pdf si prefieres no instalar nada


def generar_voucher(request, apuesta_id):
    from .models import Apuesta
    apuesta = Apuesta.objects.get(id=apuesta_id)

    html = render_to_string("voucher.html", {
        "apuesta": apuesta
    })

    pdf = pdfkit.from_string(html, False)

    response = HttpResponse(pdf, content_type="application/pdf")
    response['Content-Disposition'] = f'inline; filename=voucher_{apuesta.id}.pdf'
    return response



#  Inicio (dashboard)
@login_required
def inicio(request):
    total_apuestas = Apuesta.objects.count()
    total_recaudado = Apuesta.objects.aggregate(total=Sum('monto'))['total'] or 0
    total_premios = Premio.objects.count()
    pendientes = Premio.objects.filter(estado="Pendiente").count()

    contexto = {
        'total_apuestas': total_apuestas,
        'total_recaudado': total_recaudado,
        'total_premios': total_premios,
        'pendientes': pendientes,
    }
    return render(request, 'app_sorteos/inicio.html', contexto)


#  Registrar apuesta
@login_required
def registrar_apuesta(request):
    if request.method == 'POST':
        cliente = Cliente.objects.get(id=request.POST['cliente'])
        evento = EventoSorteo.objects.get(id=request.POST['evento'])
        numero = int(request.POST['numero'])
        monto = float(request.POST['monto'])

        # Bonificación si cumple años en el mes actual
        if cliente.cumple_mes:
            monto = monto * 0.9  # 10% de descuento

        apuesta = Apuesta.objects.create(
            cliente=cliente,
            evento=evento,
            numero_apostado=numero,
            monto=monto,
            atendido_por=request.user
        )

        return render(request, 'app_sorteos/voucher.html', {
            'cliente': cliente,
            'evento': evento,
            'numero': numero,
            'monto': monto,
            'usuario': request.user
        })

    clientes = Cliente.objects.all().order_by('nombre')
    eventos = EventoSorteo.objects.filter(estado="Activo").order_by('fecha_evento')

    return render(request, 'app_sorteos/registro_apuesta.html', {
        'clientes': clientes,
        'eventos': eventos
    })


#  Listar apuestas
@login_required
def listar_apuestas(request):
    apuestas = Apuesta.objects.select_related('cliente', 'evento').order_by('-fecha_apuesta')
    total_recaudado = Apuesta.objects.aggregate(total=Sum('monto'))['total'] or 0
    total_apuestas = apuestas.count()

    return render(request, 'app_sorteos/lista_apuestas.html', {
        'apuestas': apuestas,
        'total_recaudado': total_recaudado,
        'total_apuestas': total_apuestas
    })


# Registrar resultado del sorteo
@login_required
def registrar_resultado(request):
    eventos = EventoSorteo.objects.filter(estado="Activo")

    if request.method == 'POST':
        evento_id = request.POST['evento']
        numero_ganador = int(request.POST['numero_ganador'])
        evento = EventoSorteo.objects.get(id=evento_id)
        evento.numero_ganador = numero_ganador
        evento.estado = "Cerrado"
        evento.save()

        # Buscar ganadores
        apuestas_ganadoras = Apuesta.objects.filter(evento=evento, numero_apostado=numero_ganador)

        if apuestas_ganadoras.exists():
            for apuesta in apuestas_ganadoras:
                premio = apuesta.monto * float(evento.sorteo.multiplicador)
                Premio.objects.create(apuesta=apuesta, monto_premio=premio, estado="Pendiente")
            evento.estado = "Con Ganador"
        else:
            evento.estado = "Desierto"

        evento.save()

        return redirect('inicio')

    return render(request, 'app_sorteos/registrar_resultado.html', {'eventos': eventos})

from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa


#  Generar reporte PDF de apuestas
@login_required
def generar_reporte_pdf(request):
    apuestas = Apuesta.objects.select_related('cliente', 'evento', 'atendido_por').order_by('-fecha_apuesta')
    total_recaudado = Apuesta.objects.aggregate(total=Sum('monto'))['total'] or 0
    total_premios = Premio.objects.aggregate(total=Sum('monto_premio'))['total'] or 0

    template_path = 'app_sorteos/reporte_pdf.html'
    context = {
        'apuestas': apuestas,
        'total_recaudado': total_recaudado,
        'total_premios': total_premios,
        'fecha': date.today()
    }

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="reporte_sorteos.pdf"'
    template = get_template(template_path)
    html = template.render(context)

    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse('Ocurrió un error al generar el PDF', status=500)
    return response

#  Vista de Login
def login_view(request):
    if request.user.is_authenticated:
        return redirect('inicio')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('inicio')
        messages.error(request, "Usuario o contraseña incorrectos.")

    form = AuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})


#  Cerrar sesión
@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

