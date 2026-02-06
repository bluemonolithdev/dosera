'use client';

import { useEffect, useState } from 'react';
import { paymentsApi } from '@/lib/api';
import { useAuthStore } from '@/stores/auth';
import type { SubscriptionPlan } from '@/types';
import { Check } from 'lucide-react';
import toast from 'react-hot-toast';

export default function PricingPage() {
  const { isAuthenticated } = useAuthStore();
  const [plans, setPlans] = useState<SubscriptionPlan[]>([]);
  const [billing, setBilling] = useState<'monthly' | 'annual'>('monthly');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    paymentsApi.getPlans()
      .then(res => setPlans(res.data.results || res.data || []))
      .catch(() => {
        // Fallback plans if API unavailable
        setPlans([
          { id: 1, name: 'Free', slug: 'free', description: '', price_monthly: '0.00', price_annual: '0.00', features: ['Access to free courses', 'Basic progress tracking', 'Community forums'], max_courses: 3, trial_days: 0 },
          { id: 2, name: 'Pro', slug: 'pro', description: '', price_monthly: '29.00', price_annual: '290.00', features: ['Unlimited course access', 'Interactive code challenges', 'Certificate generation', 'Priority support', 'Offline downloads'], max_courses: -1, trial_days: 7 },
          { id: 3, name: 'Team', slug: 'team', description: '', price_monthly: '49.00', price_annual: '490.00', features: ['Everything in Pro', 'Team analytics dashboard', 'Admin controls', 'Custom learning paths', 'SSO integration', 'Invoice billing'], max_courses: -1, trial_days: 14 },
        ]);
      })
      .finally(() => setLoading(false));
  }, []);

  const handleSubscribe = async (planSlug: string) => {
    if (!isAuthenticated) {
      window.location.href = '/register';
      return;
    }
    try {
      const res = await paymentsApi.createCheckout({ plan_slug: planSlug, billing_interval: billing });
      if (res.data.checkout_url) {
        window.location.href = res.data.checkout_url;
      }
    } catch {
      toast.error('Failed to start checkout');
    }
  };

  return (
    <div className="max-w-5xl mx-auto px-4 py-16">
      <div className="text-center mb-12">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">Simple, Transparent Pricing</h1>
        <p className="text-lg text-gray-600 max-w-2xl mx-auto">
          Start free, upgrade when you&apos;re ready. All plans include interactive video learning.
        </p>
        {/* Billing Toggle */}
        <div className="inline-flex items-center gap-3 mt-6 bg-gray-100 rounded-lg p-1">
          <button
            onClick={() => setBilling('monthly')}
            className={`px-4 py-2 rounded-md text-sm font-medium transition ${billing === 'monthly' ? 'bg-white shadow text-gray-900' : 'text-gray-500'}`}
          >
            Monthly
          </button>
          <button
            onClick={() => setBilling('annual')}
            className={`px-4 py-2 rounded-md text-sm font-medium transition ${billing === 'annual' ? 'bg-white shadow text-gray-900' : 'text-gray-500'}`}
          >
            Annual <span className="text-green-600 text-xs ml-1">Save 17%</span>
          </button>
        </div>
      </div>

      {loading ? (
        <div className="grid md:grid-cols-3 gap-6">
          {[1, 2, 3].map(i => <div key={i} className="animate-pulse bg-gray-100 rounded-2xl h-96" />)}
        </div>
      ) : (
        <div className="grid md:grid-cols-3 gap-6">
          {plans.map((plan) => {
            const price = billing === 'annual' ? parseFloat(plan.price_annual) : parseFloat(plan.price_monthly);
            const monthlyPrice = billing === 'annual' ? price / 12 : price;
            const isPro = plan.slug === 'pro';

            return (
              <div key={plan.id} className={`relative rounded-2xl border-2 p-8 ${isPro ? 'border-indigo-600 shadow-lg' : 'border-gray-200'}`}>
                {isPro && (
                  <span className="absolute -top-3 left-1/2 -translate-x-1/2 bg-indigo-600 text-white text-xs font-bold px-3 py-1 rounded-full">
                    MOST POPULAR
                  </span>
                )}
                <h3 className="text-xl font-bold text-gray-900">{plan.name}</h3>
                <div className="mt-4 mb-6">
                  <span className="text-4xl font-bold text-gray-900">${monthlyPrice.toFixed(0)}</span>
                  <span className="text-gray-500">/month</span>
                  {billing === 'annual' && price > 0 && (
                    <p className="text-sm text-gray-500 mt-1">Billed ${price.toFixed(0)} annually</p>
                  )}
                </div>
                {plan.trial_days > 0 && (
                  <p className="text-sm text-green-600 mb-4">{plan.trial_days}-day free trial</p>
                )}
                <button
                  onClick={() => price > 0 ? handleSubscribe(plan.slug) : window.location.href = '/register'}
                  className={`w-full py-3 rounded-lg font-semibold transition ${
                    isPro
                      ? 'bg-indigo-600 text-white hover:bg-indigo-700'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  {price === 0 ? 'Get Started Free' : 'Start Free Trial'}
                </button>
                <ul className="mt-6 space-y-3">
                  {plan.features.map((feature) => (
                    <li key={feature} className="flex items-start gap-2 text-sm">
                      <Check className="h-4 w-4 text-green-500 shrink-0 mt-0.5" />
                      <span className="text-gray-600">{feature}</span>
                    </li>
                  ))}
                </ul>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
