import secrets
from datetime import timedelta
from uuid import uuid4

from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View
from django.views.decorators.http import require_POST

from .forms import AddressCreationForm, CheckOtpForm, LoginForm, RegisterForm
from .models import Otp, User

OTP_RESEND_DELAY = timedelta(seconds=60)


def redirect_next(request):
    """Redirect to ?next= only when it points to this site."""
    url = request.GET.get('next')
    if url and url_has_allowed_host_and_scheme(
        url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return redirect(url)
    return redirect('home:home')


class UserLogin(View):
    template_name = 'account/login.html'

    def get(self, request):
        return render(request, self.template_name, {'form': LoginForm()})

    def post(self, request):
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(request, **form.cleaned_data)
            if user is not None:
                login(request, user)
                return redirect_next(request)
            form.add_error(None, 'Wrong phone/email or password')
        return render(request, self.template_name, {'form': form})


class OtpLoginView(View):
    template_name = 'account/otp_login.html'

    def get(self, request):
        return render(request, self.template_name, {'form': RegisterForm()})

    def post(self, request):
        form = RegisterForm(request.POST)
        if form.is_valid():
            phone = form.cleaned_data['phone']
            recent = timezone.now() - OTP_RESEND_DELAY
            if Otp.objects.filter(phone=phone, expiration_date__gt=recent).exists():
                form.add_error('phone', 'Please wait a minute before asking for a new code')
            else:
                Otp.objects.filter(phone=phone).delete()
                otp = Otp.objects.create(
                    phone=phone, code=secrets.randbelow(900000) + 100000, token=str(uuid4())
                )
                # No SMS gateway is connected: show the code in the terminal while developing.
                if settings.DEBUG:
                    print(f'One-time code for {phone}: {otp.code}')
                return redirect(reverse('account:check_otp') + '?token=' + otp.token)
        return render(request, self.template_name, {'form': form})


class CheckOtpView(View):
    template_name = 'account/check_otp.html'

    def get(self, request):
        return render(request, self.template_name, {'form': CheckOtpForm()})

    def post(self, request):
        form = CheckOtpForm(request.POST)
        if form.is_valid():
            otp = Otp.objects.filter(token=request.GET.get('token', '')).first()
            if otp is None or otp.is_unusable():
                form.add_error(None, 'This code has expired. Please request a new one')
            elif not otp.check_code(form.cleaned_data['code']):
                form.add_error(None, 'Wrong code')
            else:
                user, _ = User.objects.get_or_create(phone=otp.phone)
                otp.delete()
                if user.is_active:
                    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                    return redirect('home:home')
                form.add_error(None, 'This account is disabled')
        return render(request, self.template_name, {'form': form})


@require_POST
def logout_view(request):
    logout(request)
    return redirect('home:home')


class AddAddressView(LoginRequiredMixin, View):
    template_name = 'account/add_address.html'

    def get(self, request):
        return render(request, self.template_name, {'form': AddressCreationForm()})

    def post(self, request):
        form = AddressCreationForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            address.save()
            return redirect_next(request)
        return render(request, self.template_name, {'form': form})
