<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import Button from './ui/Button.vue'
import Input from './ui/Input.vue'
import Textarea from './ui/Textarea.vue'
import Card from './ui/Card.vue'
import CardHeader from './ui/CardHeader.vue'
import CardTitle from './ui/CardTitle.vue'
import CardDescription from './ui/CardDescription.vue'
import CardContent from './ui/CardContent.vue'
import Label from './ui/Label.vue'
import { FileText, ShoppingBag, Globe, Users, MessageSquare, Palette, Maximize, Plus, Trash2, Upload, Smartphone } from 'lucide-vue-next'

const router = useRouter()

// Loading state
const isSubmitting = ref(false)

// Form data
const formData = reactive({
  campaign_name: '',
  products: [{ name: '', image: null, imagePreview: null }],
  target_markets: [{ region: '', countries: '' }],
  target_audience: {
    age: '',
    profile: '',
    interests: ''
  },
  campaign_message: '',
  brand_guidelines: {
    primary_color: '#EB1000',
    secondary_color: '#FFFFFF',
    logo_placement: 'top-right',
    logo: null,
    logoPreview: null
  },
  aspect_ratios: ['1:1', '9:16', '16:9'],
  additional_information: ''
})

const aspectRatioOptions = ['1:1', '9:16', '16:9']
const logoPlacementOptions = ['top-left', 'top-right', 'bottom-left', 'bottom-right', 'center']

// Platform presets for aspect ratios
const platformPresets = {
  'Instagram': ['1:1', '9:16'],
  'TikTok': ['9:16'],
  'YouTube': ['16:9'],
  'Facebook': ['1:1', '16:9']
}

// Methods
const addProduct = () => {
  formData.products.push({ name: '', image: null, imagePreview: null })
}

const removeProduct = (index) => {
  if (formData.products.length > 1) {
    formData.products.splice(index, 1)
  }
}

const handleImageUpload = (event, index) => {
  const file = event.target.files[0]
  if (file) {
    formData.products[index].image = file
    
    // Create preview
    const reader = new FileReader()
    reader.onload = (e) => {
      formData.products[index].imagePreview = e.target.result
    }
    reader.readAsDataURL(file)
  }
}

const removeImage = (index) => {
  formData.products[index].image = null
  formData.products[index].imagePreview = null
}

const handleLogoUpload = (event) => {
  const file = event.target.files[0]
  if (file) {
    formData.brand_guidelines.logo = file
    
    // Create preview
    const reader = new FileReader()
    reader.onload = (e) => {
      formData.brand_guidelines.logoPreview = e.target.result
    }
    reader.readAsDataURL(file)
  }
}

const removeLogo = () => {
  formData.brand_guidelines.logo = null
  formData.brand_guidelines.logoPreview = null
}

const addMarket = () => {
  formData.target_markets.push({ region: '', countries: '' })
}

const removeMarket = (index) => {
  if (formData.target_markets.length > 1) {
    formData.target_markets.splice(index, 1)
  }
}

const toggleAspectRatio = (ratio) => {
  const index = formData.aspect_ratios.indexOf(ratio)
  if (index > -1) {
    formData.aspect_ratios.splice(index, 1)
  } else {
    formData.aspect_ratios.push(ratio)
  }
}

const selectPlatform = (platform) => {
  const ratios = platformPresets[platform]
  // Add ratios that aren't already selected
  ratios.forEach(ratio => {
    if (!formData.aspect_ratios.includes(ratio)) {
      formData.aspect_ratios.push(ratio)
    }
  })
}

const loadExample = async () => {
  try {
    const response = await fetch('/demo_files/campaign_data.json')
    if (!response.ok) {
      throw new Error('Failed to load example data')
    }
    const data = await response.json()
    
    formData.campaign_name = data.campaign_name
    
    // Load products with images
    formData.products = await Promise.all(data.products.map(async (p) => {
      const product = {
        name: typeof p === 'string' ? p : p.name,
        image: null,
        imagePreview: null
      }
      
      // Load product image if specified
      if (p.image) {
        try {
          const imgResponse = await fetch(`/demo_files/${p.image}`)
          const blob = await imgResponse.blob()
          const reader = new FileReader()
          const base64 = await new Promise((resolve) => {
            reader.onload = () => resolve(reader.result)
            reader.readAsDataURL(blob)
          })
          product.imagePreview = base64
        } catch (err) {
          console.warn(`Could not load image for ${product.name}:`, err)
        }
      }
      
      return product
    }))
    
    formData.target_markets = data.target_markets.map(m => ({
      region: m.region,
      countries: m.countries.join(', ')
    }))
    formData.target_audience = data.target_audience
    formData.campaign_message = data.campaign_message
    formData.brand_guidelines = {
      primary_color: data.brand_guidelines.primary_color,
      secondary_color: data.brand_guidelines.secondary_color,
      logo_placement: data.brand_guidelines.logo_placement,
      logo: null,
      logoPreview: null
    }
    
    // Load brand logo if specified
    if (data.brand_guidelines.logo) {
      try {
        const logoResponse = await fetch(`/demo_files/${data.brand_guidelines.logo}`)
        const blob = await logoResponse.blob()
        const reader = new FileReader()
        const base64 = await new Promise((resolve) => {
          reader.onload = () => resolve(reader.result)
          reader.readAsDataURL(blob)
        })
        formData.brand_guidelines.logoPreview = base64
      } catch (err) {
        console.warn('Could not load logo:', err)
      }
    }
    
    formData.aspect_ratios = data.aspect_ratios
    formData.additional_information = data.additional_information
    
    // Show success feedback
    console.log('✅ Example campaign loaded successfully with images!')
  } catch (error) {
    console.error('Error loading example:', error)
    alert('❌ Failed to load example campaign. Please check the console for details.')
  }
}

const generateJson = async () => {
  // Prevent double submission
  if (isSubmitting.value) return
  
  isSubmitting.value = true
  
  // Build the JSON structure
  const outputData = {
    campaign_name: formData.campaign_name,
    products: formData.products
      .filter(p => p.name.trim())
      .map(p => ({
        name: p.name,
        image: p.imagePreview || null
      })),
    target_markets: formData.target_markets.map(m => ({
      region: m.region,
      countries: m.countries.split(',').map(c => c.trim()).filter(c => c)
    })),
    target_audience: formData.target_audience,
    campaign_message: formData.campaign_message,
    brand_guidelines: {
      primary_color: formData.brand_guidelines.primary_color,
      secondary_color: formData.brand_guidelines.secondary_color,
      logo_placement: formData.brand_guidelines.logo_placement,
      logo_path: formData.brand_guidelines.logoPreview || null
    },
    aspect_ratios: formData.aspect_ratios,
    additional_information: formData.additional_information
  }
  
  // Send to backend
  try {
    console.log('📤 Sending campaign to backend...')
    
    const response = await fetch('http://localhost:8000/api/campaign', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(outputData)
    })
    
    if (!response.ok) {
      const errorText = await response.text()
      console.error('❌ Error response:', errorText)
      throw new Error(`Backend returned ${response.status}: ${errorText}`)
    }
    
    const result = await response.json()
    console.log('✅ Campaign created:', result.job_id)
    
    // Redirect immediately to campaigns page with the new campaign selected
    await router.push(`/campaigns?id=${result.job_id}`)
  } catch (error) {
    console.error('❌ Error sending to backend:', error)
    alert(`⚠️ Error: ${error.message}\n\nMake sure the API is running on http://localhost:8000`)
    isSubmitting.value = false
  }
}

const clearForm = () => {
  formData.campaign_name = ''
  formData.products = [{ name: '', image: null, imagePreview: null }]
  formData.target_markets = [{ region: '', countries: '' }]
  formData.target_audience = { age: '', profile: '', interests: '' }
  formData.campaign_message = ''
  formData.brand_guidelines = {
    primary_color: '#EB1000',
    secondary_color: '#FFFFFF',
    logo_placement: 'top-right',
    logo: null,
    logoPreview: null
  }
  formData.aspect_ratios = ['1:1', '9:16', '16:9']
  formData.additional_information = ''
}
</script>

<template>
  <div class="space-y-6">
    <!-- Action Buttons -->
    <div class="flex gap-3 justify-center">
      <Button @click="loadExample" variant="outline" size="lg">
        <Upload class="w-4 h-4" />
        Load GreenTea+ Example
      </Button>
    </div>

    <!-- Campaign Information & Products - Side by Side -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Campaign Information -->
      <Card>
        <CardHeader>
          <div class="flex items-center gap-2">
            <FileText class="w-5 h-5 text-primary" />
            <CardTitle>Campaign Information</CardTitle>
          </div>
          <CardDescription>Basic details about your campaign</CardDescription>
        </CardHeader>
        <CardContent class="space-y-4">
          <div class="space-y-2">
            <Label>Campaign Name *</Label>
            <Input 
              v-model="formData.campaign_name" 
              placeholder="e.g., Fresh Start Morning"
            />
          </div>
        </CardContent>
      </Card>

      <!-- Products -->
      <Card>
        <CardHeader>
          <div class="flex items-center gap-2">
            <ShoppingBag class="w-5 h-5 text-primary" />
            <CardTitle>Products</CardTitle>
          </div>
          <CardDescription>Add the products featured in this campaign</CardDescription>
        </CardHeader>
        <CardContent class="space-y-4">
          <div v-for="(product, index) in formData.products" :key="index" class="space-y-3 p-4 border rounded-lg">
            <div class="flex gap-2">
              <Input 
                v-model="formData.products[index].name" 
                placeholder="e.g., GreenTea+ Original"
                class="flex-1"
              />
              <Button 
                v-if="formData.products.length > 1"
                @click="removeProduct(index)" 
                variant="outline" 
                size="icon"
              >
                <Trash2 class="w-4 h-4" />
              </Button>
            </div>
            
            <!-- Image Upload -->
            <div class="space-y-2">
              <Label class="text-xs text-muted-foreground">Product Image (optional)</Label>
              <div v-if="product.imagePreview" class="relative">
                <img 
                  :src="product.imagePreview" 
                  alt="Product preview" 
                  class="w-full h-32 object-cover rounded-md border"
                />
                <Button
                  @click="removeImage(index)"
                  variant="destructive"
                  size="sm"
                  class="absolute top-2 right-2"
                >
                  <Trash2 class="w-3 h-3" />
                </Button>
              </div>
              <div v-else class="flex items-center gap-2">
                <label 
                  :for="`product-image-${index}`"
                  class="flex items-center justify-center gap-2 px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 cursor-pointer"
                >
                  <Upload class="w-4 h-4" />
                  Upload Image
                </label>
                <input
                  :id="`product-image-${index}`"
                  type="file"
                  accept="image/*"
                  @change="handleImageUpload($event, index)"
                  class="hidden"
                />
              </div>
            </div>
          </div>
          <Button @click="addProduct" variant="outline" size="sm" class="w-full">
            <Plus class="w-4 h-4" />
            Add Product
          </Button>
        </CardContent>
      </Card>
    </div>

    <!-- Campaign Message -->
    <Card>
      <CardHeader>
        <div class="flex items-center gap-2">
          <MessageSquare class="w-5 h-5 text-primary" />
          <CardTitle>Campaign Message</CardTitle>
        </div>
        <CardDescription>The main message of your campaign</CardDescription>
      </CardHeader>
      <CardContent>
        <Textarea 
          v-model="formData.campaign_message" 
          placeholder="Start your day fresh and focused — with the natural energy of GreenTea+."
          rows="3"
        />
      </CardContent>
    </Card>

    <!-- Target Markets & Target Audience - Side by Side -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Target Markets -->
      <Card>
        <CardHeader>
          <div class="flex items-center gap-2">
            <Globe class="w-5 h-5 text-primary" />
            <CardTitle>Target Markets</CardTitle>
          </div>
          <CardDescription>Define regions and countries for your campaign</CardDescription>
        </CardHeader>
        <CardContent class="space-y-4">
          <div v-for="(market, index) in formData.target_markets" :key="index" class="space-y-3 p-4 border rounded-lg">
            <div class="flex items-center justify-between">
              <h4 class="font-medium text-sm">Market {{ index + 1 }}</h4>
              <Button 
                v-if="formData.target_markets.length > 1"
                @click="removeMarket(index)" 
                variant="ghost" 
                size="sm"
              >
                <Trash2 class="w-4 h-4" />
              </Button>
            </div>
            <div class="space-y-3">
              <div class="space-y-2">
                <Label>Region *</Label>
                <Input 
                  v-model="market.region" 
                  placeholder="e.g., Europe"
                />
              </div>
              <div class="space-y-2">
                <Label>Countries (comma-separated) *</Label>
                <Input 
                  v-model="market.countries" 
                  placeholder="e.g., France, Germany"
                />
              </div>
            </div>
          </div>
          <Button @click="addMarket" variant="outline" size="sm" class="w-full">
            <Plus class="w-4 h-4" />
            Add Market
          </Button>
        </CardContent>
      </Card>

      <!-- Target Audience -->
      <Card>
        <CardHeader>
          <div class="flex items-center gap-2">
            <Users class="w-5 h-5 text-primary" />
            <CardTitle>Target Audience</CardTitle>
          </div>
          <CardDescription>Define who this campaign is for</CardDescription>
        </CardHeader>
        <CardContent class="space-y-4">
          <div class="space-y-2">
            <Label>Age Range *</Label>
            <Input 
              v-model="formData.target_audience.age" 
              placeholder="e.g., 18-35"
            />
          </div>
          <div class="space-y-2">
            <Label>Profile *</Label>
            <Input 
              v-model="formData.target_audience.profile" 
              placeholder="e.g., Urban professionals"
            />
          </div>
          <div class="space-y-2">
            <Label>Interests *</Label>
            <Input 
              v-model="formData.target_audience.interests" 
              placeholder="e.g., Health-conscious"
            />
          </div>
        </CardContent>
      </Card>
    </div>

    <!-- Brand Guidelines & Aspect Ratios - Side by Side -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Brand Guidelines -->
      <Card>
        <CardHeader>
          <div class="flex items-center gap-2">
            <Palette class="w-5 h-5 text-primary" />
            <CardTitle>Brand Guidelines</CardTitle>
          </div>
          <CardDescription>Visual identity for your campaign</CardDescription>
        </CardHeader>
        <CardContent class="space-y-4">
          <div class="space-y-2">
            <Label>Primary Color *</Label>
            <div class="flex gap-2">
              <input 
                type="color" 
                v-model="formData.brand_guidelines.primary_color"
                class="w-12 h-10 rounded border cursor-pointer"
              />
              <Input 
                v-model="formData.brand_guidelines.primary_color" 
                class="flex-1"
              />
            </div>
          </div>
          <div class="space-y-2">
            <Label>Secondary Color *</Label>
            <div class="flex gap-2">
              <input 
                type="color" 
                v-model="formData.brand_guidelines.secondary_color"
                class="w-12 h-10 rounded border cursor-pointer"
              />
              <Input 
                v-model="formData.brand_guidelines.secondary_color" 
                class="flex-1"
              />
            </div>
          </div>
          
          <!-- Brand Logo Upload -->
          <div class="space-y-2">
            <Label>Brand Logo (optional)</Label>
            <div v-if="formData.brand_guidelines.logoPreview" class="relative">
              <img 
                :src="formData.brand_guidelines.logoPreview" 
                alt="Brand logo preview" 
                class="w-full h-32 object-contain rounded-md border bg-gray-50 p-2"
              />
              <Button
                @click="removeLogo"
                variant="destructive"
                size="sm"
                class="absolute top-2 right-2"
              >
                <Trash2 class="w-3 h-3" />
              </Button>
            </div>
            <div v-else class="flex items-center gap-2">
              <label 
                for="brand-logo"
                class="flex items-center justify-center gap-2 px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 cursor-pointer"
              >
                <Upload class="w-4 h-4" />
                Upload Logo
              </label>
              <input
                id="brand-logo"
                type="file"
                accept="image/*"
                @change="handleLogoUpload"
                class="hidden"
              />
            </div>
          </div>
          
          <div class="space-y-2">
            <Label>Logo Placement *</Label>
            <select 
              v-model="formData.brand_guidelines.logo_placement"
              class="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
            >
              <option v-for="option in logoPlacementOptions" :key="option" :value="option">
                {{ option }}
              </option>
            </select>
          </div>
        </CardContent>
      </Card>

      <!-- Aspect Ratios -->
      <Card>
        <CardHeader>
          <div class="flex items-center gap-2">
            <Maximize class="w-5 h-5 text-primary" />
            <CardTitle>Aspect Ratios</CardTitle>
          </div>
          <CardDescription>Select aspect ratios for your campaign visuals</CardDescription>
        </CardHeader>
        <CardContent class="space-y-4">
          <!-- Platform Presets -->
          <div class="space-y-2">
            <Label class="flex items-center gap-2">
              <Smartphone class="w-4 h-4" />
              Quick Select by Platform
            </Label>
            <div class="grid grid-cols-2 gap-2">
              <button
                v-for="(ratios, platform) in platformPresets"
                :key="platform"
                @click="selectPlatform(platform)"
                class="px-3 py-2 text-xs font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 transition-colors text-left"
              >
                {{ platform }}
              </button>
            </div>
          </div>

          <!-- Manual Selection -->
          <div class="space-y-2">
            <Label>Manual Selection</Label>
            <div class="flex flex-wrap gap-2">
              <button
                v-for="ratio in aspectRatioOptions"
                :key="ratio"
                @click="toggleAspectRatio(ratio)"
                :class="[
                  'px-4 py-2 rounded-md text-sm font-medium transition-colors',
                  formData.aspect_ratios.includes(ratio)
                    ? 'bg-primary text-white'
                    : 'bg-secondary text-secondary-foreground hover:bg-secondary/80'
                ]"
              >
                {{ ratio }}
              </button>
            </div>
          </div>

          <!-- Selected Ratios Display -->
          <div v-if="formData.aspect_ratios.length > 0" class="pt-2 border-t">
            <p class="text-xs text-muted-foreground">
              Selected: <span class="font-medium">{{ formData.aspect_ratios.join(', ') }}</span>
            </p>
          </div>
        </CardContent>
      </Card>
    </div>

    <!-- Additional Information -->
    <Card>
      <CardHeader>
        <CardTitle>Additional Information</CardTitle>
        <CardDescription>Localization guidelines and other notes</CardDescription>
      </CardHeader>
      <CardContent>
        <Textarea 
          v-model="formData.additional_information" 
          placeholder="### 🌍 Localization Guidelines&#10;French: Emphasize 'naturel' and morning freshness..."
          rows="5"
        />
      </CardContent>
    </Card>

    <!-- Action Buttons -->
    <div class="flex gap-3 justify-center pt-4">
      <Button @click="clearForm" variant="outline" size="lg" :disabled="isSubmitting">
        Clear Form
      </Button>
      <Button @click="generateJson" size="lg" class="px-8" :disabled="isSubmitting">
        <span v-if="isSubmitting">Creating Campaign...</span>
        <span v-else>Generate</span>
      </Button>
    </div>
  </div>
</template>

