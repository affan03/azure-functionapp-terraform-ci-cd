# Azure Function App with Terraform & GitHub Actions CI/CD

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Setup Instructions](#setup-instructions)
- [API Usage](#api-usage)
- [CI/CD Pipeline](#cicd-pipeline)
- [Infrastructure as Code](#infrastructure-as-code)
- [Testing](#testing)
- [Technologies Used](#technologies-used)

## 🎯 Overview

This project demonstrates a complete serverless application deployment workflow on Azure, featuring:

- **Serverless API**: Python-based Azure Function that generates color palettes
- **Infrastructure as Code**: Terraform manages all Azure resources
- **Automated Deployment**: GitHub Actions handles both infrastructure provisioning and code deployment
- **Manual Approval**: Production deployments require approval for safety

## ✨ Features

### Color Palette Generator API

The API generates color palettes using various color theory schemes:

- **Monochromatic**: Different shades of the same hue
- **Analogous**: Colors adjacent on the color wheel
- **Complementary**: Colors opposite on the color wheel
- **Triadic**: Three evenly spaced colors on the color wheel
- **Random**: Randomly generated harmonious colors

Output formats supported:
- HEX (`#FF5733`)
- RGB (`rgb(255, 87, 51)`)
- HSL (`hsl(14, 100%, 60%)`)

## 🏗️ Architecture

```
┌─────────────┐
│   GitHub    │
│  Repository │
└──────┬──────┘
       │
       ├─────────────────────┐
       │                     │
       ▼                     ▼
┌──────────────┐    ┌─────────────────┐
│  Terraform   │    │  Function App   │
│   Workflow   │    │    Workflow     │
│ (on demand)  │    │ (on push/manual)│
└──────┬───────┘    └────────┬────────┘
       │                     │
       ▼                     ▼
┌──────────────────────────────────┐
│        Azure Cloud               │
│  ┌─────────────────────────┐    │
│  │   Resource Group        │    │
│  │  ┌──────────────────┐   │    │
│  │  │ Function App     │   │    │
│  │  │ (Python 3.10)    │   │    │
│  │  └──────────────────┘   │    │
│  │  ┌──────────────────┐   │    │
│  │  │ App Service Plan │   │    │
│  │  │ (Consumption Y1) │   │    │
│  │  └──────────────────┘   │    │
│  │  ┌──────────────────┐   │    │
│  │  │ Storage Account  │   │    │
│  │  └──────────────────┘   │    │
│  └─────────────────────────┘    │
└──────────────────────────────────┘
```

## 📁 Project Structure

```
azure-functionapp-terraform-ci-cd/
├── .github/
│   └── workflows/
│       ├── function-deploy.yml    # Deploys function code
│       └── terraform-apply.yml    # Provisions infrastructure
├── functionapp/
│   ├── __init__.py                # Function app code
│   └── requirements.txt           # Python dependencies
├── iac/
│   ├── main.tf                    # Main Terraform configuration
│   ├── variables.tf               # Input variables
│   └── outputs.tf                 # Output values
├── host.json                      # Function app configuration
└── README.md                      # This file
```

## 🔧 Prerequisites

Before you begin, ensure you have:

1. **Azure Account**: An active Azure subscription
2. **GitHub Account**: For repository hosting and Actions
3. **Azure CLI** (for local testing): `az cli` installed
4. **Terraform** (for local testing): Version 1.6.6+
5. **Python 3.10+** (for local development)

## 🚀 Setup Instructions

### 1. Fork/Clone the Repository

```bash
git clone https://github.com/affan03/azure-functionapp-terraform-ci-cd.git
cd azure-functionapp-terraform-ci-cd
```

### 2. Set Up Azure Service Principal

Create a service principal for GitHub Actions authentication:

```bash
az ad sp create-for-rbac --name "github-actions-sp" \
  --role contributor \
  --scopes /subscriptions/{subscription-id} \
  --sdk-auth
```

This outputs a JSON object. Save it for the next step.

### 3. Configure GitHub Secrets

In your GitHub repository, go to **Settings > Secrets and variables > Actions** and add:

| Secret Name | Description | Example Value |
|------------|-------------|---------------|
| `AZURE_CREDENTIALS` | Output from service principal creation | `{"clientId": "...", ...}` |
| `FUNCTION_APP_NAME` | Name of your function app | `my-palette-function` |

### 4. Configure Terraform Backend (Optional)

For production use, configure a remote backend in `iac/main.tf`:

```hcl
terraform {
  backend "azurerm" {
    resource_group_name  = "terraform-state-rg"
    storage_account_name = "tfstate12345"
    container_name       = "tfstate"
    key                  = "function-app.tfstate"
  }
}
```

### 5. Deploy Infrastructure

1. Go to **Actions** tab in GitHub
2. Select **Terraform Apply - Azure Function App**
3. Click **Run workflow**
4. The workflow will:
   - Run `terraform plan` to detect changes
   - Wait for manual approval (if changes detected)
   - Apply changes after approval

### 6. Deploy Function Code

The function code deploys automatically when you:
- Push changes to `functionapp/**`, `host.json`, or `requirements.txt`
- Manually trigger the **Deploy Azure Function App Code** workflow

## 📡 API Usage

Once deployed, your function is available at:

```
https://{your-function-app-name}.azurewebsites.net/api/palette
```

### Endpoint

**GET** `/api/palette`

### Query Parameters

| Parameter | Type | Default | Options | Description |
|-----------|------|---------|---------|-------------|
| `count` | integer | 5 | 1-10 | Number of colors to generate |
| `scheme` | string | random | `monochromatic`, `analogous`, `complementary`, `triadic`, `random` | Color scheme type |
| `format` | string | hex | `hex`, `rgb`, `hsl` | Output format |

### Example Requests

**Generate 5 random colors in HEX format:**
```bash
curl "https://your-function.azurewebsites.net/api/palette"
```

**Generate 3 monochromatic colors in RGB:**
```bash
curl "https://your-function.azurewebsites.net/api/palette?count=3&scheme=monochromatic&format=rgb"
```

**Generate complementary palette in HSL:**
```bash
curl "https://your-function.azurewebsites.net/api/palette?scheme=complementary&format=hsl"
```

### Example Response

```json
{
  "palette": [
    {"value": "#8B4A9E"},
    {"value": "#6A3B7D"},
    {"value": "#4A2C5D"},
    {"value": "#2B1D3D"},
    {"value": "#0C0E1D"}
  ],
  "scheme": "monochromatic",
  "count": 5,
  "format": "hex"
}
```

## 🔄 CI/CD Pipeline

### Infrastructure Deployment Workflow

**File**: `.github/workflows/terraform-apply.yml`

**Trigger**: Manual (`workflow_dispatch`)

**Process**:
1. **Plan Job**: 
   - Checks out code
   - Authenticates with Azure
   - Runs `terraform init`
   - Runs `terraform plan` to detect changes
   - Outputs whether changes exist

2. **Apply Job** (only if changes detected):
   - Requires manual approval via GitHub Environment
   - Runs `terraform apply` to provision/update resources

**Key Features**:
- Manual approval gate prevents accidental infrastructure changes
- Only runs when actual changes are detected
- Uses Azure credentials stored in GitHub Secrets

### Function Code Deployment Workflow

**File**: `.github/workflows/function-deploy.yml`

**Triggers**:
- Push to `functionapp/**`, `host.json`, or `requirements.txt`
- Manual trigger via `workflow_dispatch`

**Process**:
1. Checks out repository code
2. Authenticates with Azure using service principal
3. Deploys function code using `Azure/functions-action@v1`

**Key Features**:
- Automatic deployment on code changes
- Fast deployment (typically < 2 minutes)
- Uses ZIP deployment method

## 🏗️ Infrastructure as Code

### Terraform Configuration

The `iac/` directory contains all Terraform configurations:

#### `main.tf` - Resources Created

1. **Resource Group**: Container for all resources
   ```hcl
   resource "azurerm_resource_group" "rg"
   ```

2. **Storage Account**: Required for Azure Functions runtime
   ```hcl
   resource "azurerm_storage_account" "storage"
   ```
   - Name format: `{function-name}sa` (normalized)
   - Tier: Standard
   - Replication: LRS (Locally Redundant Storage)

3. **App Service Plan**: Defines compute resources
   ```hcl
   resource "azurerm_service_plan" "plan"
   ```
   - SKU: Y1 (Consumption plan - pay per execution)
   - OS: Linux

4. **Linux Function App**: The serverless function
   ```hcl
   resource "azurerm_linux_function_app" "function"
   ```
   - Runtime: Python 3.10
   - Connects to storage account and app service plan

#### `variables.tf` - Configurable Parameters

Key variables you can customize:
- `name`: Function app name
- `location`: Azure region (e.g., "East US")
- `python_version`: Python runtime version
- `service_plan_sku`: Pricing tier

#### `outputs.tf` - Exported Values

Outputs available after deployment:
- `function_app_name`: Name of the deployed function
- `resource_group_name`: Resource group name

## 🧪 Testing

### 1. Test Locally (Optional)

Install Azure Functions Core Tools:
```bash
npm install -g azure-functions-core-tools@4
```

Install Python dependencies:
```bash
cd functionapp
pip install -r requirements.txt
```

Run locally:
```bash
func start
```

Test endpoint:
```bash
curl "http://localhost:7071/api/palette?count=3&scheme=triadic"
```

### 2. Test Deployed Function

After deployment, test your live endpoint:

```bash
# Test basic functionality
curl "https://your-function.azurewebsites.net/api/palette"

# Test different schemes
curl "https://your-function.azurewebsites.net/api/palette?scheme=complementary&count=4"

# Test different formats
curl "https://your-function.azurewebsites.net/api/palette?format=rgb"

# Test error handling (invalid count)
curl "https://your-function.azurewebsites.net/api/palette?count=15"
```

### 3. Monitor Function

In Azure Portal:
1. Navigate to your Function App
2. Go to **Monitor** or **Application Insights**
3. View execution logs, errors, and performance metrics

## 🛠️ Technologies Used

| Technology | Purpose |
|-----------|---------|
| **Azure Functions** | Serverless compute platform |
| **Python 3.10** | Runtime language |
| **Terraform** | Infrastructure as Code |
| **GitHub Actions** | CI/CD automation |
| **Azure Resource Manager** | Azure resource management |
| **Azure Storage** | Function app storage backend |

### Python Libraries

- `azure-functions`: Azure Functions SDK
- `colorsys`: Color space conversions (HSL ↔ RGB)
- `json`: JSON serialization
- `random`: Random color generation

## 📝 How It Works

### Color Generation Algorithm

1. **Base Color Selection**: Generates a random base hue (0-1)

2. **Scheme Application**:
   - **Monochromatic**: Varies saturation and lightness
   - **Analogous**: Shifts hue by 8% for each color
   - **Complementary**: Alternates between base and opposite hue
   - **Triadic**: Uses 3 hues 120° apart
   - **Random**: Generates completely random HSL values

3. **Color Space Conversion**: Converts HSL → RGB using `colorsys`

4. **Format Output**: Transforms to requested format (HEX/RGB/HSL)

### Deployment Flow

```
Code Change → GitHub Push → Workflow Trigger → Azure Login → Deploy → Live Function
```

For infrastructure changes:
```
Manual Trigger → Terraform Plan → Show Changes → Manual Approval → Terraform Apply → Infrastructure Updated
```

## 🤝 Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 🙏 Acknowledgments

- Azure Functions documentation
- Terraform Azure Provider
- GitHub Actions community

---

**Built with ❤️ using Azure, Terraform, and GitHub Actions**