# eSewa Payment Integration Guide

## Overview
This Django application now includes a complete eSewa payment gateway integration for processing payments securely.

## Features

✅ **Payment Form** - User-friendly payment form with preset amounts
✅ **Transaction Tracking** - All payments are recorded in the database
✅ **eSewa Integration** - Seamless integration with eSewa payment gateway
✅ **Payment Verification** - Automatic verification of payments with eSewa
✅ **Success/Failure Handling** - Proper handling of payment callbacks
✅ **Admin Dashboard** - Manage all payments from Django admin
✅ **User Authentication** - Associate payments with authenticated users

## Setup Instructions

### 1. Database Migration
The Payment model has been created and migrated. The database now includes a `home_payment` table.

### 2. URL Configuration
Payment URLs have been added to `accounts/urls.py`:

```
/accounts/payment/              - Payment form and initiation
/accounts/payment/success/      - Success callback from eSewa
/accounts/payment/failure/      - Failure callback from eSewa
```

### 3. Environment Variables (Optional)
For production, add these to your `.env` file:

```
ESEWA_MERCHANT_CODE=EPAYTEST       # Test/Production merchant code
ESEWA_URL=https://uat.esewa.com.np/epay/main  # Test URL
ESEWA_VERIFY_URL=https://uat.esewa.com.np/epay/transrec
```

## Payment Flow

1. **User Initiates Payment**
   - User navigates to `/accounts/payment/`
   - Selects amount and optional description
   - Clicks "Proceed to Payment"

2. **Payment Form Generated**
   - Application generates unique transaction ID
   - Payment record created in database (status: pending)
   - User redirected to eSewa form

3. **eSewa Payment Processing**
   - User completes payment on eSewa platform
   - eSewa redirects back to success or failure URL

4. **Payment Verification**
   - Application verifies payment with eSewa
   - Updates payment status in database
   - Shows success or failure message to user

## Database Schema

### Payment Model Fields

```python
- transaction_id (CharField): Unique transaction identifier
- amount (DecimalField): Payment amount in NPR
- user (ForeignKey): Associated user (optional)
- status (CharField): pending, completed, failed, cancelled
- esewa_ref_id (CharField): eSewa's reference ID after payment
- created_at (DateTimeField): Payment creation timestamp
- updated_at (DateTimeField): Last update timestamp
- description (TextField): Payment description/purpose
```

## eSewa Payment Parameters

The integration uses the following eSewa parameters:

```
amt     - Amount
pdc     - Product delivery charge (0 for digital)
psc     - Product service charge (0 for digital)
txAmt   - Tax amount (0)
tAmt    - Total amount (same as amt for digital)
pid     - Product/Transaction ID (auto-generated UUID)
scd     - Service code (EPAYTEST for test)
su      - Success URL
fu      - Failure URL
```

## Testing

### Test Merchant Code
- **Code**: EPAYTEST
- **URL**: https://uat.esewa.com.np/epay/main
- **Verify URL**: https://uat.esewa.com.np/epay/transrec

### Test Payment Credentials
Use any test credentials on the eSewa test portal. Check eSewa documentation for test accounts.

## Admin Dashboard

Access payment records from Django admin:

1. Navigate to `/admin/`
2. Login with admin credentials
3. Go to "Home" → "Payments"
4. View, filter, and search payment records

**Available Filters:**
- Status (Pending, Completed, Failed, Cancelled)
- Created Date

**Search Fields:**
- Transaction ID
- eSewa Reference ID

## Views and Functions

### `esewa_payment(request)`
- **GET**: Display payment form
- **POST**: Create payment and redirect to eSewa

### `payment_success(request)`
- Handles successful payment callback
- Verifies payment with eSewa
- Updates payment status
- Shows success page

### `payment_failure(request)`
- Handles failed payment callback
- Updates payment status to failed
- Shows failure page with retry option

## Error Handling

The system handles several error cases:

1. **Invalid Amount** - Validates amount > 0
2. **Missing Parameters** - Checks required callback parameters
3. **Payment Not Found** - Handles orphaned transactions
4. **Verification Failed** - Marks payment as failed
5. **Network Errors** - Handles eSewa connectivity issues

## Security Considerations

### Implemented Security Measures:

✅ CSRF Protection - All forms include CSRF tokens
✅ UUID Transaction IDs - Prevents ID guessing
✅ Payment Verification - Confirms with eSewa before marking complete
✅ User Association - Ties payments to authenticated users when possible
✅ Readonly Fields - Transaction ID and timestamps are readonly in admin
✅ Status Tracking - Full audit trail of payment status changes

### For Production:

1. Use HTTPS only
2. Store merchant code in environment variables
3. Implement IP whitelisting for callbacks
4. Add rate limiting to payment endpoints
5. Log all payment transactions
6. Implement payment reconciliation process
7. Add email notifications for important events

## Common Issues and Solutions

### Issue: Payment created but user returns to home
**Solution**: The payment verification might be pending. Check the payment status in admin.

### Issue: eSewa test site not loading
**Solution**: Ensure test credentials are correct. Check eSewa documentation.

### Issue: Payment marked as failed but deducted from account
**Solution**: Contact eSewa support. May be a timing issue with verification.

## Next Steps

1. ✅ Test with eSewa test account
2. ✅ Set up email notifications for payments
3. ✅ Implement payment history page for users
4. ✅ Add payment receipt generation (PDF)
5. ✅ Set up production eSewa account
6. ✅ Implement payment reconciliation task
7. ✅ Add webhook logging for debugging

## Support

For issues with:
- **Django Integration**: Check logs at `/admin/`
- **eSewa**: Visit https://esewa.com.np
- **Payment Verification**: Check eSewa test credentials

## Migration Details

**Migration File**: `home/migrations/0003_add_payment_model.py`

This migration creates the Payment model with:
- Indexed transaction_id for fast lookup
- Foreign key to AUTH_USER_MODEL
- Proper status choices
- Automatic timestamp fields

Run migrations with:
```bash
python manage.py migrate home
```
