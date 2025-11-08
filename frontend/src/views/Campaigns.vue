<template>
  <div class="flex h-[calc(100vh-200px)]">
    <!-- Sidebar -->
    <div class="w-80 border-r bg-white p-4 overflow-y-auto">
      <div class="mb-4">
        <h2 class="text-lg font-semibold mb-2">Campaigns</h2>
        <p class="text-sm text-muted-foreground mb-4">
          {{ campaigns.length }} campaign{{ campaigns.length !== 1 ? 's' : '' }} total
        </p>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="space-y-2">
        <div v-for="i in 3" :key="i" class="h-20 bg-gray-100 rounded-lg animate-pulse"></div>
      </div>

      <!-- Empty State -->
      <div v-else-if="campaigns.length === 0" class="text-center py-8">
        <FolderOpen class="w-12 h-12 text-gray-400 mx-auto mb-2" />
        <p class="text-sm text-muted-foreground">No campaigns yet</p>
        <router-link to="/" class="text-sm text-primary hover:underline mt-2 inline-block">
          Create your first campaign
        </router-link>
      </div>

      <!-- Campaign List -->
      <div v-else class="space-y-2">
        <div
          v-for="campaign in campaigns"
          :key="campaign.id"
          :class="[
            'group relative rounded-lg border transition-all',
            selectedCampaignId === campaign.id
              ? 'bg-primary/10 border-primary'
              : 'bg-white hover:bg-gray-50 border-gray-200'
          ]"
        >
          <button
            @click="selectCampaign(campaign.id)"
            class="w-full text-left p-3 pr-10"
          >
            <div class="font-medium text-sm truncate">{{ campaign.campaign_name }}</div>
            <div class="text-xs text-muted-foreground mt-1">
              {{ campaign.products_count }} products · {{ campaign.markets_count }} markets
            </div>
            <div class="text-xs text-muted-foreground mt-1">
              {{ formatDate(campaign.created_at) }}
            </div>
          </button>
          <button
            @click.stop="deleteCampaignFromList(campaign.id, campaign.campaign_name)"
            class="absolute right-2 top-1/2 -translate-y-1/2 p-1.5 rounded hover:bg-red-100 text-gray-400 hover:text-red-600 transition-colors opacity-0 group-hover:opacity-100"
            title="Delete campaign"
          >
            <Trash2 class="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>

    <!-- Main Content -->
    <div class="flex-1 overflow-y-auto p-8">
      <!-- No Selection -->
      <div v-if="!selectedCampaignId" class="flex items-center justify-center h-full">
        <div class="text-center">
          <FileText class="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <h3 class="text-lg font-medium text-gray-900 mb-2">No campaign selected</h3>
          <p class="text-sm text-muted-foreground">
            Select a campaign from the sidebar to view details
          </p>
        </div>
      </div>

      <!-- Loading Campaign Details -->
      <div v-else-if="loadingDetails" class="space-y-4">
        <div class="h-8 bg-gray-100 rounded w-1/3 animate-pulse"></div>
        <div class="h-64 bg-gray-100 rounded animate-pulse"></div>
      </div>

      <!-- Campaign Details -->
      <div v-else-if="selectedCampaign" class="max-w-4xl">
        <div class="mb-6 flex items-start justify-between">
          <div>
            <h2 class="text-2xl font-bold text-gray-900 mb-2">
              {{ selectedCampaign.campaign_name }}
            </h2>
            <p class="text-sm text-muted-foreground">
              Created {{ formatDate(selectedCampaign.created_at) }}
            </p>
          </div>
          <button
            @click="confirmDelete"
            class="px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-md transition-colors flex items-center gap-2"
          >
            <Trash2 class="w-4 h-4" />
          </button>
        </div>

        <div class="space-y-6">
          <!-- Products -->
          <Card>
            <CardHeader>
              <div class="flex items-center gap-2">
                <ShoppingBag class="w-5 h-5 text-primary" />
                <CardTitle>Products</CardTitle>
              </div>
            </CardHeader>
            <CardContent>
              <div class="space-y-3">
                <div 
                  v-for="(product, index) in selectedCampaign.products" 
                  :key="index"
                  class="flex items-center gap-3 p-3 border rounded-lg"
                >
                  <div v-if="product.image" class="w-16 h-16 rounded overflow-hidden flex-shrink-0">
                    <img :src="product.image" :alt="product.name" class="w-full h-full object-cover" />
                  </div>
                  <div v-else class="w-16 h-16 rounded bg-gray-100 flex items-center justify-center flex-shrink-0">
                    <Package class="w-6 h-6 text-gray-400" />
                  </div>
                  <div class="font-medium">{{ product.name }}</div>
                </div>
              </div>
            </CardContent>
          </Card>

          <!-- Target Markets -->
          <Card>
            <CardHeader>
              <div class="flex items-center gap-2">
                <Globe class="w-5 h-5 text-primary" />
                <CardTitle>Target Markets</CardTitle>
              </div>
            </CardHeader>
            <CardContent>
              <div class="space-y-3">
                <div 
                  v-for="(market, index) in selectedCampaign.target_markets" 
                  :key="index"
                  class="p-3 border rounded-lg"
                >
                  <div class="font-medium">{{ market.region }}</div>
                  <div class="text-sm text-muted-foreground mt-1">
                    {{ market.countries.join(', ') }}
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          <!-- Target Audience -->
          <Card>
            <CardHeader>
              <div class="flex items-center gap-2">
                <Users class="w-5 h-5 text-primary" />
                <CardTitle>Target Audience</CardTitle>
              </div>
            </CardHeader>
            <CardContent>
              <div class="space-y-2">
                <div>
                  <span class="font-medium">Age:</span> {{ selectedCampaign.target_audience.age }}
                </div>
                <div>
                  <span class="font-medium">Profile:</span> {{ selectedCampaign.target_audience.profile }}
                </div>
                <div>
                  <span class="font-medium">Interests:</span> {{ selectedCampaign.target_audience.interests }}
                </div>
              </div>
            </CardContent>
          </Card>

          <!-- Campaign Message -->
          <Card>
            <CardHeader>
              <div class="flex items-center gap-2">
                <MessageSquare class="w-5 h-5 text-primary" />
                <CardTitle>Campaign Message</CardTitle>
              </div>
            </CardHeader>
            <CardContent>
              <p class="text-gray-700">{{ selectedCampaign.campaign_message }}</p>
            </CardContent>
          </Card>

          <!-- Brand Guidelines -->
          <Card>
            <CardHeader>
              <div class="flex items-center gap-2">
                <Palette class="w-5 h-5 text-primary" />
                <CardTitle>Brand Guidelines</CardTitle>
              </div>
            </CardHeader>
            <CardContent>
              <div class="space-y-3">
                <div class="flex items-center gap-3">
                  <div 
                    class="w-12 h-12 rounded border"
                    :style="{ backgroundColor: selectedCampaign.brand_guidelines.primary_color }"
                  ></div>
                  <div>
                    <div class="text-sm font-medium">Primary Color</div>
                    <div class="text-sm text-muted-foreground">
                      {{ selectedCampaign.brand_guidelines.primary_color }}
                    </div>
                  </div>
                </div>
                <div class="flex items-center gap-3">
                  <div 
                    class="w-12 h-12 rounded border"
                    :style="{ backgroundColor: selectedCampaign.brand_guidelines.secondary_color }"
                  ></div>
                  <div>
                    <div class="text-sm font-medium">Secondary Color</div>
                    <div class="text-sm text-muted-foreground">
                      {{ selectedCampaign.brand_guidelines.secondary_color }}
                    </div>
                  </div>
                </div>
                <div>
                  <span class="font-medium">Logo Placement:</span> 
                  {{ selectedCampaign.brand_guidelines.logo_placement }}
                </div>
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
            </CardHeader>
            <CardContent>
              <div class="flex flex-wrap gap-2">
                <div 
                  v-for="ratio in selectedCampaign.aspect_ratios" 
                  :key="ratio"
                  class="px-3 py-1 bg-primary/10 text-primary rounded-md text-sm font-medium"
                >
                  {{ ratio }}
                </div>
              </div>
            </CardContent>
          </Card>

          <!-- Additional Information -->
          <Card v-if="selectedCampaign.additional_information">
            <CardHeader>
              <CardTitle>Additional Information</CardTitle>
            </CardHeader>
            <CardContent>
              <pre class="text-sm text-gray-700 whitespace-pre-wrap font-sans">{{ selectedCampaign.additional_information }}</pre>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { 
  FolderOpen, 
  FileText, 
  ShoppingBag, 
  Globe, 
  Users, 
  MessageSquare, 
  Palette, 
  Maximize,
  Package,
  Trash2
} from 'lucide-vue-next'
import Card from '../components/ui/Card.vue'
import CardHeader from '../components/ui/CardHeader.vue'
import CardTitle from '../components/ui/CardTitle.vue'
import CardContent from '../components/ui/CardContent.vue'

const campaigns = ref([])
const loading = ref(true)
const selectedCampaignId = ref(null)
const selectedCampaign = ref(null)
const loadingDetails = ref(false)

const API_URL = 'http://localhost:8000'

// Fetch campaigns list
const fetchCampaigns = async () => {
  try {
    loading.value = true
    const response = await fetch(`${API_URL}/api/campaigns`)
    campaigns.value = await response.json()
  } catch (error) {
    console.error('Error fetching campaigns:', error)
  } finally {
    loading.value = false
  }
}

// Fetch campaign details
const selectCampaign = async (campaignId) => {
  try {
    selectedCampaignId.value = campaignId
    loadingDetails.value = true
    
    // Fetch job details which includes campaign data
    const response = await fetch(`${API_URL}/api/campaign/${campaignId}`)
    const job = await response.json()
    
    // Fetch full campaign data
    const campaignResponse = await fetch(`${API_URL}/api/campaigns`)
    const allCampaigns = await campaignResponse.json()
    const campaignSummary = allCampaigns.find(c => c.id === campaignId)
    
    // Get full campaign details from database
    const fullCampaignResponse = await fetch(`${API_URL}/api/campaign/${campaignId}/details`)
    selectedCampaign.value = await fullCampaignResponse.json()
    
  } catch (error) {
    console.error('Error fetching campaign details:', error)
  } finally {
    loadingDetails.value = false
  }
}

// Format date
const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', { 
    year: 'numeric', 
    month: 'short', 
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// Delete campaign (from detail view)
const confirmDelete = async () => {
  if (!selectedCampaign.value) return
  await deleteCampaignFromList(selectedCampaignId.value, selectedCampaign.value.campaign_name)
}

// Delete campaign (from sidebar or detail view)
const deleteCampaignFromList = async (campaignId, campaignName) => {
  const confirmed = confirm(
    `Are you sure you want to delete "${campaignName}"?\n\nThis action cannot be undone.`
  )
  
  if (!confirmed) return
  
  try {
    const response = await fetch(`${API_URL}/api/campaign/${campaignId}`, {
      method: 'DELETE'
    })
    
    const result = await response.json()
    
    if (result.status === 'success') {
      // Remove from list
      campaigns.value = campaigns.value.filter(c => c.id !== campaignId)
      
      // Clear selection if deleted campaign was selected
      if (selectedCampaignId.value === campaignId) {
        selectedCampaignId.value = null
        selectedCampaign.value = null
      }
      
      alert(`✅ ${result.message}`)
    } else {
      alert(`❌ Error: ${result.error}`)
    }
  } catch (error) {
    console.error('Error deleting campaign:', error)
    alert('❌ Failed to delete campaign')
  }
}

onMounted(() => {
  fetchCampaigns()
})
</script>

