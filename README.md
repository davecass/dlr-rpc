# In-Park Capacity (IPC) Modeling & Forecasting

## High-Level Overview

This repository contains a two-stage analytical pipeline used to model and forecast In-Park Capacity (IPC) by park, operating day, and time of day. The solution separates model development from model scoring to support repeatable forecasting and operational decision-making.

---

## Architecture

The workflow consists of two programs that are run sequentially:

1. **IPC Model Development**  
   Builds and validates regression-based IPC models using historical data.

2. **IPC Forecasting / Scoring**  
   Applies the published model parameters to new operational inputs to generate IPC forecasts.

Program 1 produces model parameters that are directly consumed by Program 2.

---

## Program 1: IPC Model Development

**Purpose**  
Develop statistical IPC models by Park Hours and Time of Day using historical attendance, operating hours, and calendar effects.

**Key Functions**
- Feature engineering (day-of-week, seasonality, operating hours, attendance mix)
- Model segmentation by Park Hours × Time of Day
- Stepwise variable selection
- Linear regression modeling
- Holdout and in-sample performance evaluation
- Export of coefficients and diagnostics

**Primary Output**
- IPC Model Parameters – {PARK}.xlsx

---

## Program 2: IPC Forecasting / Scoring

**Purpose**  
Generate IPC forecasts for new dates by applying previously generated model parameters.

**Key Functions**
- Recreates all model drivers
- Applies coefficients to operational inputs
- Aggregates driver contributions into IPC forecasts
- Produces formatted Excel forecast outputs

**Primary Output**
- IPC Forecast – {PARK}.xlsx

---

## End-to-End Flow

Historical Data → Model Development → Model Parameters → Forecast Scoring → IPC Forecast Output

---

## Design Principles

- Clear separation of modeling and forecasting
- Consistent feature engineering across both programs
- Transparent, Excel-based outputs for operational use
- Scalable by park, operating profile, and time of day

---

## Ownership & Maintenance

- Program 1 should be rerun periodically to refresh model coefficients
- Any changes to feature engineering must be reflected in both programs
- Program 2 should never modify model parameters