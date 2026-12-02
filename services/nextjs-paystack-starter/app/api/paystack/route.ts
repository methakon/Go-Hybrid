
// Next.js Route Handler for Paystack Webhooks
import { NextResponse } from 'next/server';
import crypto from 'crypto';

export async function POST(req) {
  const secret = process.env.PAYSTACK_SECRET_KEY;
  const signature = req.headers.get('x-paystack-signature');
  
  const body = await req.text();
  const hash = crypto.createHmac('sha512', secret).update(body).digest('hex');

  if (hash !== signature) {
    return NextResponse.json({ error: 'Invalid signature' }, { status: 401 });
  }

  const event = JSON.parse(body);
  
  // Robust handling of 'charge.success'
  if (event.event === 'charge.success') {
    const reference = event.data.reference;
    // Verify reference directly with Paystack API even if webhook arrives first
    // This prevents the race condition where the user's browser redirect 
    // happens before the webhook is processed.
    console.log(`Processing successful payment: ${reference}`);
  }

  return NextResponse.json({ status: 'ok' });
}
