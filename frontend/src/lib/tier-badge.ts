import type { VariantProps } from 'class-variance-authority'

import { badgeVariants } from '@/components/ui/badge'

type BadgeVariant = NonNullable<VariantProps<typeof badgeVariants>['variant']>

/** Map spread tier to shadcn Badge variant + optional accent (learning UI, not bank branding). */
export function tierBadgeProps(tier: string): {
  variant: BadgeVariant
  className?: string
} {
  const t = tier.toUpperCase()
  switch (t) {
    case 'ELITE':
      return {
        variant: 'default',
        className:
          'bg-violet-600 text-white border-transparent hover:bg-violet-600/90',
      }
    case 'PLATINUM':
      return { variant: 'secondary' }
    case 'GOLD':
      return { variant: 'outline', className: 'border-amber-600/50 text-amber-200' }
    case 'SILVER':
      return { variant: 'outline', className: 'text-muted-foreground' }
    case 'STANDARD':
    default:
      return { variant: 'outline' }
  }
}
