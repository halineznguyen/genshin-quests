'use client'

export function ChainQuestCard() {
    return (
        <div className="w-full chain-quest flex flex-row">
            <div className="flex flex-column">
                {/* Quest name */}
                <h6 className="text-main">Quest Title</h6>
                {/* Remaining days */}
                <p className="text-main">Remaining Days: 3 days</p>
            </div>
            
            {/* Reward */}
            <p className="text-main">60</p>
        </div>
    )
}