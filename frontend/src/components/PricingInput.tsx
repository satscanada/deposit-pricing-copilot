import { type FormEvent, useState } from 'react'

import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { cn } from '@/lib/utils'
import {
  DEFAULT_PRICING_PRODUCT,
  PRICING_PRODUCT_OPTIONS,
  type PricingRecommendPayload,
  SEED_CUSTOMER_IDS,
  TENOR_MONTHS_MAX,
  TENOR_MONTHS_MIN,
} from '@/types/pricing'

const INPUT_SELECT_CLASS =
  'h-8 w-full min-w-0 rounded-lg border border-input bg-transparent px-2.5 py-1 text-base transition-colors outline-none focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50 disabled:pointer-events-none disabled:cursor-not-allowed disabled:bg-input/50 disabled:opacity-50 aria-invalid:border-destructive aria-invalid:ring-3 aria-invalid:ring-destructive/20 md:text-sm dark:bg-input/30 dark:disabled:bg-input/80 dark:aria-invalid:border-destructive/50 dark:aria-invalid:ring-destructive/40'

type FieldErrors = Partial<Record<keyof PricingRecommendPayload, string>>

export type PricingInputProps = {
  /** Called with a payload that satisfies API validation when the user submits. */
  onSubmit: (payload: PricingRecommendPayload) => void | Promise<void>
  defaultValues?: Partial<PricingRecommendPayload>
  disabled?: boolean
  submitLabel?: string
  className?: string
}

function validateFields(
  customerId: string,
  product: string,
  tenorStr: string,
  depositStr: string,
): FieldErrors {
  const errors: FieldErrors = {}
  const trimmedId = customerId.trim()

  if (!trimmedId) {
    errors.customer_id = 'Customer ID is required'
  } else if (trimmedId.length > 64) {
    errors.customer_id = 'Max 64 characters'
  }

  const trimmedProduct = product.trim()
  if (!trimmedProduct) {
    errors.product = 'Product is required'
  }

  const tenorTrim = tenorStr.trim()
  if (!/^\d+$/.test(tenorTrim)) {
    errors.tenor_months = `Enter a whole number from ${TENOR_MONTHS_MIN} to ${TENOR_MONTHS_MAX}`
  } else {
    const tenor = Number.parseInt(tenorTrim, 10)
    if (tenor < TENOR_MONTHS_MIN || tenor > TENOR_MONTHS_MAX) {
      errors.tenor_months = `Enter a whole number from ${TENOR_MONTHS_MIN} to ${TENOR_MONTHS_MAX}`
    }
  }

  const depositTrim = depositStr.trim()
  if (depositTrim === '') {
    errors.deposit_amount = 'Enter an amount greater than zero'
  } else {
    const deposit = Number.parseFloat(depositTrim)
    if (!Number.isFinite(deposit) || deposit <= 0) {
      errors.deposit_amount = 'Enter an amount greater than zero'
    }
  }

  return errors
}

function buildPayload(
  customerId: string,
  product: string,
  tenorStr: string,
  depositStr: string,
): PricingRecommendPayload {
  const tenorTrim = tenorStr.trim()
  const depositTrim = depositStr.trim()
  return {
    customer_id: customerId.trim(),
    product: product.trim(),
    tenor_months: Number.parseInt(tenorTrim, 10),
    deposit_amount: Number.parseFloat(depositTrim),
  }
}

export function PricingInput({
  onSubmit,
  defaultValues,
  disabled = false,
  submitLabel = 'Get recommendation',
  className,
}: PricingInputProps) {
  const [customerId, setCustomerId] = useState(
    () => defaultValues?.customer_id ?? 'C001',
  )
  const [product, setProduct] = useState(
    () => defaultValues?.product ?? DEFAULT_PRICING_PRODUCT,
  )
  const [tenorStr, setTenorStr] = useState(() =>
    String(defaultValues?.tenor_months ?? 12),
  )
  const [depositStr, setDepositStr] = useState(() =>
    String(defaultValues?.deposit_amount ?? 50_000),
  )
  const [errors, setErrors] = useState<FieldErrors>({})

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const next = validateFields(customerId, product, tenorStr, depositStr)
    setErrors(next)
    if (Object.keys(next).length > 0) {
      return
    }
    await Promise.resolve(
      onSubmit(buildPayload(customerId, product, tenorStr, depositStr)),
    )
  }

  return (
    <Card className={cn('w-full max-w-md', className)}>
      <CardHeader>
        <CardTitle>Pricing request</CardTitle>
        <CardDescription>
          Customer, product, tenor, and deposit amount sent to the pricing API.
        </CardDescription>
      </CardHeader>
      <form onSubmit={handleSubmit} noValidate>
        <CardContent className="space-y-4">
          <div className="group space-y-2">
            <Label htmlFor="pricing-customer-id">Customer ID</Label>
            <Input
              id="pricing-customer-id"
              name="customer_id"
              autoComplete="off"
              maxLength={64}
              value={customerId}
              onChange={(e) => setCustomerId(e.target.value)}
              disabled={disabled}
              aria-invalid={Boolean(errors.customer_id)}
              aria-describedby={
                errors.customer_id ? 'pricing-customer-id-error' : undefined
              }
              list="pricing-customer-suggestions"
            />
            <datalist id="pricing-customer-suggestions">
              {SEED_CUSTOMER_IDS.map((id) => (
                <option key={id} value={id} />
              ))}
            </datalist>
            {errors.customer_id ? (
              <p
                id="pricing-customer-id-error"
                className="text-destructive text-xs"
                role="alert"
              >
                {errors.customer_id}
              </p>
            ) : null}
          </div>

          <div className="group space-y-2">
            <Label htmlFor="pricing-product">Product</Label>
            <select
              id="pricing-product"
              name="product"
              value={product}
              onChange={(e) => setProduct(e.target.value)}
              disabled={disabled}
              aria-invalid={Boolean(errors.product)}
              className={INPUT_SELECT_CLASS}
            >
              {PRICING_PRODUCT_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
            {errors.product ? (
              <p className="text-destructive text-xs" role="alert">
                {errors.product}
              </p>
            ) : null}
          </div>

          <div className="group space-y-2">
            <Label htmlFor="pricing-tenor">Tenor (months)</Label>
            <Input
              id="pricing-tenor"
              name="tenor_months"
              type="number"
              inputMode="numeric"
              min={TENOR_MONTHS_MIN}
              max={TENOR_MONTHS_MAX}
              step={1}
              value={tenorStr}
              onChange={(e) => setTenorStr(e.target.value)}
              disabled={disabled}
              aria-invalid={Boolean(errors.tenor_months)}
              aria-describedby={
                errors.tenor_months ? 'pricing-tenor-error' : undefined
              }
            />
            {errors.tenor_months ? (
              <p
                id="pricing-tenor-error"
                className="text-destructive text-xs"
                role="alert"
              >
                {errors.tenor_months}
              </p>
            ) : null}
          </div>

          <div className="group space-y-2">
            <Label htmlFor="pricing-deposit">Deposit amount</Label>
            <Input
              id="pricing-deposit"
              name="deposit_amount"
              type="number"
              inputMode="decimal"
              min={0.01}
              step="any"
              value={depositStr}
              onChange={(e) => setDepositStr(e.target.value)}
              disabled={disabled}
              aria-invalid={Boolean(errors.deposit_amount)}
              aria-describedby={
                errors.deposit_amount ? 'pricing-deposit-error' : undefined
              }
            />
            {errors.deposit_amount ? (
              <p
                id="pricing-deposit-error"
                className="text-destructive text-xs"
                role="alert"
              >
                {errors.deposit_amount}
              </p>
            ) : null}
          </div>
        </CardContent>
        <CardFooter className="justify-end">
          <Button type="submit" disabled={disabled}>
            {submitLabel}
          </Button>
        </CardFooter>
      </form>
    </Card>
  )
}
