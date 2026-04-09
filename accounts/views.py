import uuid
import requests

from django.shortcuts import redirect, render
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from home.models import Payment


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('articles:home')
        else:
            messages.error(request, 'Invalid username or password. Please try again.')

    return render(request, 'accounts/login.html')

def register_view(request):
    pass

def logout_view(request):
    logout(request)
    return redirect('articles:home')


@require_http_methods(["GET", "POST"])
def esewa_payment(request):
    """Initiate eSewa payment"""
    if request.method == 'POST':
        amount = request.POST.get('amount', 100)
        description = request.POST.get('description', 'Payment for services')
        
        try:
            amount = float(amount)
            if amount <= 0:
                messages.error(request, 'Amount must be greater than 0')
                return render(request, 'payment.html', {'error': 'Invalid amount'})
        except ValueError:
            messages.error(request, 'Invalid amount')
            return render(request, 'payment.html', {'error': 'Invalid amount'})
        
        # Create payment transaction
        transaction_id = str(uuid.uuid4())
        payment = Payment.objects.create(
            transaction_id=transaction_id,
            amount=amount,
            user=request.user if request.user.is_authenticated else None,
            description=description,
            status='pending'
        )
        
        context = {
            'amount': int(amount),  # eSewa requires integer amount
            'pid': payment.transaction_id,
            'esewa_url': 'https://uat.esewa.com.np/epay/main',  # Test URL
            'success_url': request.build_absolute_uri(reverse('accounts:payment_success')),
            'failure_url': request.build_absolute_uri(reverse('accounts:payment_failure')),
        }
        return render(request, 'payment.html', context)
    
    # GET request - show payment form
    description = request.GET.get('description', '')
    amount = request.GET.get('amount', 100)
    context = {
        'default_amount': amount,
        'description': description,
    }
    return render(request, 'payment_form.html', context)


@require_http_methods(["GET"])
def payment_success(request):
    """Handle eSewa payment success callback"""
    try:
        oid = request.GET.get('oid')  # Order ID (transaction_id)
        amt = request.GET.get('amt')  # Amount
        refId = request.GET.get('refId')  # Reference ID from eSewa
        
        if not all([oid, amt, refId]):
            messages.error(request, 'Invalid payment callback parameters')
            return redirect('articles:home')
        
        # Get the payment
        try:
            payment = Payment.objects.get(transaction_id=oid)
        except Payment.DoesNotExist:
            messages.error(request, 'Payment record not found')
            return redirect('articles:home')
        
        # Verify payment with eSewa
        verify_url = 'https://uat.esewa.com.np/epay/transrec'
        verify_data = {
            'pid': payment.transaction_id,
            'amt': float(amt),
            'scd': 'EPAYTEST',  # Test merchant code
            'rid': refId
        }
        
        try:
            response = requests.get(verify_url, params=verify_data, timeout=10)
            response.raise_for_status()
            
            if 'Success' in response.text:
                payment.mark_completed(refId)
                messages.success(request, f'Payment successful! Reference ID: {refId}')
                return render(request, 'payment_success.html', {'payment': payment, 'refId': refId})
            else:
                payment.mark_failed()
                messages.error(request, 'Payment verification failed')
                return render(request, 'payment_failure.html', {'payment': payment, 'reason': 'Verification failed'})
        except requests.RequestException as e:
            # In case of network error, mark as pending and notify
            messages.warning(request, f'Payment received but verification is pending. Reference ID: {refId}')
            payment.esewa_ref_id = refId
            payment.save()
            return render(request, 'payment_success.html', {'payment': payment, 'refId': refId, 'pending_verification': True})
    
    except Exception as e:
        messages.error(request, f'An error occurred: {str(e)}')
        return redirect('articles:home')


@require_http_methods(["GET"])
def payment_failure(request):
    """Handle eSewa payment failure callback"""
    try:
        oid = request.GET.get('oid')  # Order ID (transaction_id)
        
        if oid:
            try:
                payment = Payment.objects.get(transaction_id=oid)
                payment.mark_failed()
            except Payment.DoesNotExist:
                pass
        
        reason = request.GET.get('reason', 'Payment was cancelled or failed')
        messages.error(request, f'Payment failed: {reason}')
        return render(request, 'payment_failure.html', {'reason': reason, 'oid': oid})
    except Exception as e:
        messages.error(request, 'Payment processing failed')
        return redirect('articles:home')