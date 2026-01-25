export interface Holding {
    id: string
    ticker: string
    name: string
    sector: string
    quantity: number
    buy_price: number
    buy_date: string
    invested_value: number
    current_price: number | null
    current_value: number | null
    pnl: number | null
    pnl_percent: number | null
}

export interface SectorAllocation {
    value: number
    percent: number
}

export interface PortfolioSummary {
    total_invested: number
    total_current_value: number
    total_pnl: number
    total_pnl_percent: number
    xirr: number | null
    holdings_count: number
    sector_allocation: Record<string, SectorAllocation>
}

export interface AddHoldingInput {
    ticker: string
    quantity: number
    buy_price: number
    buy_date: string
}
