window.SALARY_DATA = {
  "source": "employees_updated.xlsx",
  "raw_records": 7,
  "summary": {
    "employees": 6,
    "total_payroll": 48000.0,
    "mean": 8000.0,
    "median": 8250.0,
    "std": 1140.175425099138,
    "min": 6000.0,
    "max": 9000.0,
    "range": 3000.0,
    "q1": 7625.0,
    "q3": 8875.0,
    "highest_paid": [
      "Ahmed",
      "Ali"
    ],
    "lowest_paid": [
      "Khaled"
    ]
  },
  "employees": [
    {
      "name": "Ahmed",
      "salary": 9000,
      "rank": 1,
      "vs_median": 750.0,
      "vs_median_pct": 9.1,
      "vs_mean": 1000.0,
      "band": "upper quartile"
    },
    {
      "name": "Ali",
      "salary": 9000,
      "rank": 1,
      "vs_median": 750.0,
      "vs_median_pct": 9.1,
      "vs_mean": 1000.0,
      "band": "upper quartile"
    },
    {
      "name": "Sara",
      "salary": 8500,
      "rank": 3,
      "vs_median": 250.0,
      "vs_median_pct": 3.0,
      "vs_mean": 500.0,
      "band": "middle 50%"
    },
    {
      "name": "Noor",
      "salary": 8000,
      "rank": 4,
      "vs_median": -250.0,
      "vs_median_pct": -3.0,
      "vs_mean": 0.0,
      "band": "middle 50%"
    },
    {
      "name": "Maha",
      "salary": 7500,
      "rank": 5,
      "vs_median": -750.0,
      "vs_median_pct": -9.1,
      "vs_mean": -500.0,
      "band": "lower quartile"
    },
    {
      "name": "Khaled",
      "salary": 6000,
      "rank": 6,
      "vs_median": -2250.0,
      "vs_median_pct": -27.3,
      "vs_mean": -2000.0,
      "band": "lower quartile"
    }
  ],
  "audit": [
    {
      "source_row": 8,
      "name": "Noor",
      "salary": 900000,
      "issue": "implausible_salary"
    }
  ]
};
