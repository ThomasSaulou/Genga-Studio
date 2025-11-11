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
            <div class="flex items-center gap-2 mb-1">
              <span class="font-medium text-sm truncate">{{ campaign.campaign_name }}</span>
              <span 
                :class="[
                  'text-xs px-2 py-0.5 rounded-full font-medium flex-shrink-0',
                  getStatusClass(campaign.status)
                ]"
              >
                {{ getStatusLabel(campaign.status) }}
              </span>
            </div>
            <div class="text-xs text-muted-foreground mt-1">
              {{ campaign.products_count }} products · {{ campaign.markets_count }} markets
            </div>
            <div v-if="campaign.status === 'processing'" class="text-xs text-muted-foreground mt-1">
              Progress: {{ campaign.progress }}% ({{ campaign.completed_creatives }}/{{ campaign.total_creatives }})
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
      <div v-else-if="selectedCampaign" class="max-w-6xl">
        <div class="mb-6 flex items-start justify-between">
          <div>
            <div class="flex items-center gap-3 mb-2">
              <h2 class="text-2xl font-bold text-gray-900">
                {{ selectedCampaign.campaign_name }}
              </h2>
              <span 
                :class="[
                  'text-sm px-3 py-1 rounded-full font-medium',
                  getStatusClass(selectedCampaignStatus)
                ]"
              >
                {{ getStatusLabel(selectedCampaignStatus) }}
              </span>
              <router-link
                :to="`/monitoring/${selectedCampaignId}`"
                class="text-xs px-3 py-1 text-gray-600 hover:text-gray-900 border border-gray-300 rounded hover:bg-gray-50 transition-colors flex items-center gap-1"
              >
                📊 Monitoring
              </router-link>
            </div>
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

        <!-- Tabs -->
        <div class="border-b mb-6">
          <div class="flex gap-1">
            <button
              v-for="tab in tabs"
              :key="tab.id"
              @click="activeTab = tab.id"
              :class="[
                'px-4 py-3 font-medium text-sm transition-colors relative',
                activeTab === tab.id
                  ? 'text-primary'
                  : 'text-gray-600 hover:text-gray-900'
              ]"
            >
              <div class="flex items-center gap-2">
                <component :is="getIconComponent(tab.icon)" class="w-4 h-4" />
                {{ tab.label }}
              </div>
              <div 
                v-if="activeTab === tab.id"
                class="absolute bottom-0 left-0 right-0 h-0.5 bg-primary"
              ></div>
            </button>
          </div>
        </div>

        <!-- Tab Content -->
        <div>
          <!-- Brief Tab -->
          <div v-if="activeTab === 'brief'" class="space-y-6">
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
                    <img :src="getProductImageUrl(product.image)" :alt="product.name" class="w-full h-full object-cover" />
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

          <!-- Tasks Tab -->
          <div v-if="activeTab === 'tasks'" class="space-y-6">
            <Card>
              <CardHeader>
                <div class="flex items-center gap-2">
                  <CheckSquare class="w-5 h-5 text-primary" />
                  <CardTitle>Task Progress</CardTitle>
                </div>
                <p class="text-sm text-muted-foreground mt-1">
                  Track generation progress for each product
                </p>
              </CardHeader>
              <CardContent>
                <!-- Loading State -->
                <div v-if="loadingSubtasks" class="flex items-center justify-center py-12">
                  <div class="flex flex-col items-center gap-3">
                    <div class="w-12 h-12 border-4 border-primary/20 border-t-primary rounded-full animate-spin"></div>
                    <p class="text-sm text-muted-foreground">Loading tasks...</p>
                  </div>
                </div>

                <!-- Empty State -->
                <div v-else-if="!subtasks || Object.keys(subtasks).length === 0" class="text-center py-12">
                  <CheckSquare class="w-16 h-16 mx-auto mb-4 text-gray-300" />
                  <p class="text-muted-foreground">No tasks yet</p>
                  <p class="text-sm text-muted-foreground mt-2">Tasks will appear when generation starts</p>
                </div>

                <!-- Tasks List -->
                <div v-else class="space-y-6">
                  <!-- Product Section -->
                  <div v-for="(tasks, productName) in subtasks" :key="productName" class="border rounded-lg" style="overflow: visible;">
                    <div class="bg-gray-50 px-4 py-3 border-b">
                      <div class="flex items-center justify-between">
                        <h3 class="font-semibold text-lg">{{ productName }}</h3>
                        <div class="flex items-center gap-2">
                          <span class="text-sm font-medium text-green-600">
                            {{ getCompletedCount(tasks) }}/{{ tasks.length }}
                          </span>
                          <span class="text-sm text-muted-foreground">completed</span>
                        </div>
                      </div>
                    </div>

                    <!-- Task List -->
                    <div class="divide-y">
                      <div 
                        v-for="task in tasks" 
                        :key="task.id" 
                        class="p-4 hover:bg-gray-50 transition-colors relative"
                        :class="{ 'cursor-pointer': task.result_path }"
                        @click="task.result_path ? openTaskImageModal(task) : null"
                        style="overflow: visible;"
                      >
                        <div class="flex items-center justify-between">
                          <div class="flex items-center gap-3 flex-1">
                            <!-- Status Icon -->
                            <div class="flex-shrink-0">
                              <div 
                                v-if="task.status === 'completed'"
                                class="w-8 h-8 rounded-full bg-green-100 flex items-center justify-center"
                              >
                                <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-green-600">
                                  <polyline points="20 6 9 17 4 12"></polyline>
                                </svg>
                              </div>
                              <div 
                                v-else-if="task.status === 'processing'"
                                class="w-8 h-8 rounded-full bg-blue-100 flex items-center justify-center"
                              >
                                <div class="w-4 h-4 border-2 border-blue-600 border-t-transparent rounded-full animate-spin"></div>
                              </div>
                              <div 
                                v-else-if="task.status === 'failed'"
                                class="w-8 h-8 rounded-full bg-red-100 flex items-center justify-center"
                              >
                                <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-red-600">
                                  <circle cx="12" cy="12" r="10"></circle>
                                  <line x1="15" y1="9" x2="9" y2="15"></line>
                                  <line x1="9" y1="9" x2="15" y2="15"></line>
                                </svg>
                              </div>
                              <div 
                                v-else
                                class="w-8 h-8 rounded-full bg-gray-100 flex items-center justify-center"
                              >
                                <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-gray-400">
                                  <circle cx="12" cy="12" r="10"></circle>
                                </svg>
                              </div>
                            </div>

                            <!-- Task Info -->
                            <div class="flex-1">
                              <p class="font-medium text-gray-900">{{ task.task_name }}</p>
                              <p v-if="task.error" class="text-sm text-red-600 mt-1">{{ task.error }}</p>
                              <p v-if="task.result_path" class="text-sm text-blue-600 mt-1">Click to view result →</p>
                            </div>
                          </div>

                          <!-- Status Badge -->
                          <div class="flex items-center gap-2">
                            <!-- Validation Badges (for localized tasks only) -->
                            <div v-if="task.validation" class="flex items-center gap-2">
                              <Tooltip :content="task.validation.brand_compliance_comment">
                                <div 
                                  :class="[
                                    'px-2 py-1 rounded text-xs font-medium cursor-help',
                                    task.validation.brand_compliance === 'good' 
                                      ? 'bg-green-100 text-green-800 border border-green-200' 
                                      : 'bg-red-100 text-red-800 border border-red-200'
                                  ]"
                                >
                                  {{ task.validation.brand_compliance === 'good' ? '✅' : '⚠️' }} Brand
                                </div>
                              </Tooltip>
                              <Tooltip :content="task.validation.legal_content_check_comment">
                                <div 
                                  :class="[
                                    'px-2 py-1 rounded text-xs font-medium cursor-help',
                                    task.validation.legal_content_check === 'good' 
                                      ? 'bg-green-100 text-green-800 border border-green-200' 
                                      : 'bg-red-100 text-red-800 border border-red-200'
                                  ]"
                                >
                                  {{ task.validation.legal_content_check === 'good' ? '✅' : '⚠️' }} Legal
                                </div>
                              </Tooltip>
                            </div>
                            
                            <span 
                              :class="[
                                'px-3 py-1 rounded-full text-xs font-medium flex-shrink-0',
                                task.status === 'completed' ? 'bg-green-100 text-green-800' :
                                task.status === 'processing' ? 'bg-blue-100 text-blue-800' :
                                task.status === 'failed' ? 'bg-red-100 text-red-800' :
                                'bg-gray-100 text-gray-800'
                              ]"
                            >
                              {{ task.status }}
                            </span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          <!-- Heroes Tab -->
          <div v-if="activeTab === 'heroes'" class="space-y-6">
            <Card>
              <CardHeader>
                <div class="flex items-center gap-2">
                  <Image class="w-5 h-5 text-primary" />
                  <CardTitle>Hero Images</CardTitle>
                </div>
                <p class="text-sm text-muted-foreground mt-1">
                  Generated hero images for each product
                </p>
              </CardHeader>
              <CardContent>
                <!-- Show skeletons if campaign is processing/pending and no heroes yet -->
                <div v-if="shouldShowSkeletons" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  <div v-for="i in expectedHeroesCount" :key="i" class="space-y-2">
                    <Skeleton class="h-48 w-full rounded-lg" />
                    <Skeleton class="h-4 w-3/4" />
                    <Skeleton class="h-4 w-1/2" />
                  </div>
                </div>

                <!-- Empty State (only if completed and no heroes) -->
                <div v-else-if="heroes.length === 0 && selectedCampaignStatus === 'completed'" class="text-center py-12 text-muted-foreground">
                  <Image class="w-16 h-16 mx-auto mb-4 text-gray-300" />
                  <p>No hero images were generated</p>
                  <p class="text-sm mt-2">Status: {{ getStatusLabel(selectedCampaignStatus) }}</p>
                </div>

                <!-- Heroes Grid (show both generated and loading placeholders) -->
                <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  <!-- Generated heroes -->
                  <div 
                    v-for="hero in heroes" 
                    :key="hero.filename"
                    class="border rounded-lg overflow-hidden hover:shadow-lg transition-shadow cursor-pointer"
                    @click="openImageModal(hero)"
                  >
                    <img 
                      :src="`${API_URL}${hero.url}`" 
                      :alt="`${hero.product} - ${hero.market}`"
                      class="w-full h-48 object-cover"
                    />
                    <div class="p-3">
                      <p class="font-medium text-sm">{{ hero.product }}</p>
                      <p class="text-xs text-muted-foreground">{{ hero.market }}</p>
                    </div>
                  </div>
                  
                  <!-- Skeletons for remaining heroes being generated -->
                  <div 
                    v-for="i in remainingHeroesCount" 
                    :key="`skeleton-${i}`"
                    class="space-y-2"
                  >
                    <Skeleton class="h-48 w-full rounded-lg" />
                    <Skeleton class="h-4 w-3/4" />
                    <Skeleton class="h-4 w-1/2" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          <!-- Resized Tab -->
          <div v-if="activeTab === 'resized'" class="space-y-6">
            <Card>
              <CardHeader>
                <div class="flex items-center gap-2">
                  <Maximize class="w-5 h-5 text-primary" />
                  <CardTitle>Resized Images</CardTitle>
                </div>
                <p class="text-sm text-muted-foreground mt-1">
                  Hero images resized to different aspect ratios
                </p>
              </CardHeader>
              <CardContent>
                <!-- Loading State -->
                <div v-if="loadingResized" class="flex items-center justify-center py-12">
                  <div class="flex flex-col items-center gap-3">
                    <div class="w-12 h-12 border-4 border-primary/20 border-t-primary rounded-full animate-spin"></div>
                    <p class="text-sm text-muted-foreground">Loading resized images...</p>
                  </div>
                </div>

                <!-- Empty State -->
                <div v-else-if="resized.length === 0" class="text-center py-12 text-muted-foreground">
                  <Maximize class="w-16 h-16 mx-auto mb-4 text-gray-300" />
                  <p>No resized images yet</p>
                  <p class="text-sm mt-2">
                    Target ratios: {{ selectedCampaign.aspect_ratios.join(', ') }}
                  </p>
                </div>

                <!-- Resized Images Grid -->
                <div v-else>
                  <!-- Group by product -->
                  <div 
                    v-for="product in getUniqueProducts(resized)" 
                    :key="product"
                    class="mb-8 last:mb-0"
                  >
                    <h3 class="font-semibold text-lg mb-4">{{ product }}</h3>
                    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                      <div 
                        v-for="img in getResizedByProduct(product)" 
                        :key="img.filename"
                        class="border rounded-lg overflow-hidden hover:shadow-lg transition-shadow cursor-pointer"
                        @click="openResizedImageModal(img)"
                      >
                        <img 
                          :src="`${API_URL}${img.url}`" 
                          :alt="`${img.product} - ${img.aspect_ratio}`"
                          class="w-full h-48 object-cover"
                        />
                        <div class="p-3">
                          <p class="font-medium text-sm">{{ img.aspect_ratio }}</p>
                          <p class="text-xs text-muted-foreground">{{ img.filename }}</p>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          <!-- Localized Tab -->
          <div v-if="activeTab === 'localized'" class="space-y-6">
            <Card>
              <CardHeader>
                <div class="flex items-center gap-2">
                  <Globe class="w-5 h-5 text-primary" />
                  <CardTitle>Localized Images</CardTitle>
                </div>
                <p class="text-sm text-muted-foreground mt-1">
                  Resized images with localized text and messaging for each country
                </p>
              </CardHeader>
              <CardContent>
                <!-- Loading state -->
                <div v-if="loadingLocalized" class="text-center py-12">
                  <div class="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
                  <p class="mt-4 text-muted-foreground">Loading localized images...</p>
                </div>

                <!-- Empty state -->
                <div v-else-if="localized.length === 0" class="text-center py-12 text-muted-foreground">
                  <Globe class="w-16 h-16 mx-auto mb-4 text-gray-300" />
                  <p>No localized images yet</p>
                  <p class="text-sm mt-2">
                    Localized images will appear here once generated
                  </p>
                </div>

                <!-- Localized Images Grid -->
                <div v-else>
                  <!-- Group by product -->
                  <div 
                    v-for="product in getUniqueProducts(localized)" 
                    :key="product"
                    class="mb-8 last:mb-0"
                  >
                    <h3 class="font-semibold text-lg mb-4">{{ product }}</h3>
                    
                    <!-- Group by country within each product -->
                    <div 
                      v-for="country in getUniqueCountries(localized, product)"
                      :key="`${product}-${country}`"
                      class="mb-6 last:mb-0"
                    >
                      <h4 class="font-medium text-md mb-3 flex items-center gap-2">
                        <Globe class="w-4 h-4" />
                        {{ country }}
                      </h4>
                      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                        <div 
                          v-for="img in getLocalizedByProductAndCountry(product, country)" 
                          :key="img.filename"
                          class="border rounded-lg hover:shadow-lg transition-shadow cursor-pointer relative group"
                          style="overflow: visible;"
                          @click="openLocalizedImageModal(img)"
                        >
                          <div class="overflow-hidden rounded-t-lg">
                            <img 
                              :src="`${API_URL}${img.url}`" 
                              :alt="`${img.product} - ${img.aspect_ratio} - ${img.country}`"
                              class="w-full h-48 object-cover"
                            />
                          </div>
                          
                          <!-- Validation Overlay -->
                          <div v-if="img.validation" class="absolute top-2 right-2 flex flex-col gap-1 z-20">
                            <Tooltip :content="img.validation.brand_compliance_comment">
                              <div 
                                :class="[
                                  'px-2 py-1 rounded text-xs font-semibold backdrop-blur-sm cursor-help flex items-center gap-1',
                                  img.validation.brand_compliance === 'good' 
                                    ? 'bg-green-100/95 text-green-800' 
                                    : 'bg-red-100/95 text-red-800'
                                ]"
                              >
                                <span>{{ img.validation.brand_compliance === 'good' ? '✅' : '⚠️' }}</span>
                                <span>Brand</span>
                              </div>
                            </Tooltip>
                            <Tooltip :content="img.validation.legal_content_check_comment">
                              <div 
                                :class="[
                                  'px-2 py-1 rounded text-xs font-semibold backdrop-blur-sm cursor-help flex items-center gap-1',
                                  img.validation.legal_content_check === 'good' 
                                    ? 'bg-green-100/95 text-green-800' 
                                    : 'bg-red-100/95 text-red-800'
                                ]"
                              >
                                <span>{{ img.validation.legal_content_check === 'good' ? '✅' : '⚠️' }}</span>
                                <span>Legal</span>
                              </div>
                            </Tooltip>
                          </div>
                          
                          <div class="p-3">
                            <p class="font-medium text-sm">{{ img.aspect_ratio }}</p>
                            <p class="text-xs text-muted-foreground">{{ img.filename }}</p>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>

    <!-- Image Modal -->
    <div 
      v-if="selectedImage" 
      class="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4"
      @click="closeImageModal"
    >
      <div class="relative max-w-7xl max-h-[90vh] w-full h-full flex items-center justify-center">
        <!-- Close button -->
        <button
          @click="closeImageModal"
          class="absolute top-4 right-4 z-10 p-2 bg-white/10 hover:bg-white/20 rounded-full text-white transition-colors"
          title="Close (ESC)"
        >
          <svg xmlns="http://www.w3.org/2000/svg" class="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
        
        <!-- Image -->
        <img 
          :src="`${API_URL}${selectedImage.url}`" 
          :alt="`${selectedImage.product} - ${selectedImage.market}`"
          class="max-w-full max-h-full object-contain"
          @click.stop
        />
        
        <!-- Image info -->
        <div class="absolute bottom-4 left-4 bg-black/60 backdrop-blur-sm text-white px-4 py-2 rounded-lg">
          <p class="font-medium">{{ selectedImage.product }}</p>
          <p class="text-sm text-gray-300">{{ selectedImage.market }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useSSE } from '../composables/useSSE'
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
  Trash2,
  Image,
  CheckSquare
} from 'lucide-vue-next'
import Card from '../components/ui/Card.vue'
import CardHeader from '../components/ui/CardHeader.vue'
import CardTitle from '../components/ui/CardTitle.vue'
import CardContent from '../components/ui/CardContent.vue'
import Skeleton from '../components/ui/Skeleton.vue'
import Tooltip from '../components/Tooltip.vue'

const route = useRoute()
const router = useRouter()

const campaigns = ref([])
const loading = ref(true)
const selectedCampaignId = ref(null)
const selectedCampaign = ref(null)
const loadingDetails = ref(false)
const activeTab = ref('tasks')
const heroes = ref([])
const loadingHeroes = ref(false)
const expectedHeroesFromServer = ref(0)
const selectedImage = ref(null)
const subtasks = ref({})
const loadingSubtasks = ref(false)
const resized = ref([])
const loadingResized = ref(false)
const localized = ref([])
const loadingLocalized = ref(false)

const API_URL = 'http://localhost:8000'

const tabs = [
  { id: 'brief', label: 'Brief', icon: 'FileText' },
  { id: 'tasks', label: 'Tasks', icon: 'CheckSquare' },
  { id: 'heroes', label: 'Heroes', icon: 'Image' },
  { id: 'resized', label: 'Resized', icon: 'Maximize' },
  { id: 'localized', label: 'Localized', icon: 'Globe' }
]

// Get status of selected campaign
const selectedCampaignStatus = computed(() => {
  if (!selectedCampaignId.value) return 'unknown'
  const campaign = campaigns.value.find(c => c.id === selectedCampaignId.value)
  return campaign?.status || 'unknown'
})

// Calculate expected number of heroes (products × markets)
// Use server value if available, otherwise calculate from campaign data
const expectedHeroesCount = computed(() => {
  if (expectedHeroesFromServer.value > 0) {
    return expectedHeroesFromServer.value
  }
  if (!selectedCampaign.value) return 0
  return selectedCampaign.value.products.length * selectedCampaign.value.target_markets.length
})

// Calculate remaining heroes to be generated
const remainingHeroesCount = computed(() => {
  const remaining = expectedHeroesCount.value - heroes.value.length
  return remaining > 0 ? remaining : 0
})

// Should show skeletons (when processing/pending and no heroes yet)
const shouldShowSkeletons = computed(() => {
  const isProcessing = selectedCampaignStatus.value === 'processing' || selectedCampaignStatus.value === 'pending'
  return isProcessing && heroes.value.length === 0
})

// Fetch campaigns list (initial load only)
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

// SSE for campaigns list updates
const campaignsSSE = useSSE(
  `${API_URL}/api/campaigns/stream`,
  (data, eventType) => {
    if (eventType === 'campaigns') {
      campaigns.value = data
    }
  }
)

// Get icon component
const getIconComponent = (iconName) => {
  const icons = {
    'FileText': FileText,
    'CheckSquare': CheckSquare,
    'Image': Image,
    'Maximize': Maximize,
    'Globe': Globe
  }
  return icons[iconName] || FileText
}

// Get product image URL
const getProductImageUrl = (imagePath) => {
  if (!imagePath) return null
  
  // If it's already a base64 data URL, return as is
  if (imagePath.startsWith('data:')) {
    return imagePath
  }
  
  // Otherwise, it's a file path - construct URL to backend storage
  return `${API_URL}/storage/${imagePath}`
}

// Fetch heroes for selected campaign (initial load)
const fetchHeroes = async () => {
  if (!selectedCampaignId.value) return
  
  try {
    loadingHeroes.value = true
    const response = await fetch(`${API_URL}/api/campaign/${selectedCampaignId.value}/heroes`)
    const data = await response.json()
    heroes.value = data.heroes || []
  } catch (error) {
    console.error('Error fetching heroes:', error)
    heroes.value = []
  } finally {
    loadingHeroes.value = false
  }
}

// Fetch resized images for selected campaign (initial load)
const fetchResized = async () => {
  if (!selectedCampaignId.value) return
  
  try {
    loadingResized.value = true
    const response = await fetch(`${API_URL}/api/campaign/${selectedCampaignId.value}/resized`)
    const data = await response.json()
    resized.value = data.resized || []
  } catch (error) {
    console.error('Error fetching resized images:', error)
    resized.value = []
  } finally {
    loadingResized.value = false
  }
}

// Fetch localized images for selected campaign (initial load)
const fetchLocalized = async () => {
  if (!selectedCampaignId.value) return
  
  try {
    loadingLocalized.value = true
    const response = await fetch(`${API_URL}/api/campaign/${selectedCampaignId.value}/localized`)
    const data = await response.json()
    localized.value = data.localized || []
  } catch (error) {
    console.error('Error fetching localized images:', error)
    localized.value = []
  } finally {
    loadingLocalized.value = false
  }
}

// Fetch subtasks for selected campaign
const fetchSubtasks = async () => {
  if (!selectedCampaignId.value) return
  
  try {
    // Only show loading on first load
    if (Object.keys(subtasks.value).length === 0) {
      loadingSubtasks.value = true
    }
    
    const response = await fetch(`${API_URL}/api/campaign/${selectedCampaignId.value}/subtasks`)
    const data = await response.json()
    
    // Only update if data has actually changed (to prevent scroll reset)
    const newSubtasks = data.subtasks || {}
    const currentJSON = JSON.stringify(subtasks.value)
    const newJSON = JSON.stringify(newSubtasks)
    
    if (currentJSON !== newJSON) {
      subtasks.value = newSubtasks
    }
  } catch (error) {
    console.error('Error fetching subtasks:', error)
    if (Object.keys(subtasks.value).length === 0) {
      subtasks.value = {}
    }
  } finally {
    loadingSubtasks.value = false
  }
}

// Get completed count for tasks
const getCompletedCount = (tasks) => {
  return tasks.filter(t => t.status === 'completed').length
}

// Get unique products from resized images
const getUniqueProducts = (resizedImages) => {
  const products = new Set(resizedImages.map(img => img.product))
  return Array.from(products)
}

// Get resized images for a specific product
const getResizedByProduct = (productName) => {
  return resized.value.filter(img => img.product === productName)
}

// Get unique countries from localized images for a specific product
const getUniqueCountries = (localizedImages, productName) => {
  const countries = new Set(
    localizedImages
      .filter(img => img.product === productName)
      .map(img => img.country)
  )
  return Array.from(countries)
}

// Get localized images for a specific product and country
const getLocalizedByProductAndCountry = (productName, country) => {
  return localized.value.filter(img => img.product === productName && img.country === country)
}

// Open task result image
const openTaskImageModal = (task) => {
  if (task.result_path) {
    selectedImage.value = {
      url: task.result_path,
      product: task.task_name,
      market: ''
    }
    document.body.style.overflow = 'hidden'
  }
}

// SSE for campaign updates (status + heroes)
let campaignSSE = null

const startCampaignSSE = () => {
  stopCampaignSSE()
  
  if (!selectedCampaignId.value) return
  
  campaignSSE = useSSE(
    `${API_URL}/api/campaign/${selectedCampaignId.value}/stream`,
    async (data, eventType) => {
      if (eventType === 'update') {
        // Update expected heroes count
        if (data.expected_heroes) {
          expectedHeroesFromServer.value = data.expected_heroes
        }
        
        // Update campaign status in the list
        const campaignIndex = campaigns.value.findIndex(c => c.id === selectedCampaignId.value)
        if (campaignIndex !== -1) {
          campaigns.value[campaignIndex].status = data.status
          campaigns.value[campaignIndex].progress = data.progress
          campaigns.value[campaignIndex].completed_creatives = data.completed_creatives
        }
        
        // Fetch heroes if count changed (added OR removed)
        if (data.heroes_count !== heroes.value.length) {
          await fetchHeroes()
        }
        
        // Update subtasks from SSE (no API call needed!)
        if (data.subtasks) {
          const currentJSON = JSON.stringify(subtasks.value)
          const newJSON = JSON.stringify(data.subtasks)
          if (currentJSON !== newJSON) {
            subtasks.value = data.subtasks
            
            // If we're on the resized tab and there are completed resize tasks, refresh resized images
            if (activeTab.value === 'resized') {
              const hasCompletedResize = Object.values(data.subtasks).flat().some(
                task => task.task_name.startsWith('Resize to') && task.status === 'completed'
              )
              if (hasCompletedResize) {
                await fetchResized()
              }
            }
            
            // If we're on the localized tab and there are completed localization tasks, refresh localized images
            if (activeTab.value === 'localized') {
              const hasCompletedLocalization = Object.values(data.subtasks).flat().some(
                task => task.task_name.startsWith('Localize for') && task.status === 'completed'
              )
              if (hasCompletedLocalization) {
                await fetchLocalized()
              }
            }
          }
        }
      } else if (eventType === 'complete') {
        // Update expected heroes count
        if (data.expected_heroes) {
          expectedHeroesFromServer.value = data.expected_heroes
        }
        
        // Final fetch when complete
        await fetchHeroes()
        await fetchResized()
        await fetchLocalized()
        
        // Update final subtasks from SSE
        if (data.subtasks) {
          subtasks.value = data.subtasks
        }
      }
    }
  )
  
  campaignSSE.connect()
}

const stopCampaignSSE = () => {
  if (campaignSSE) {
    campaignSSE.disconnect()
    campaignSSE = null
  }
}

// Fetch campaign details
const selectCampaign = async (campaignId) => {
  try {
    selectedCampaignId.value = campaignId
    loadingDetails.value = true
    activeTab.value = 'tasks' // Reset to tasks tab when selecting a campaign
    heroes.value = [] // Reset heroes
    subtasks.value = {} // Reset subtasks
    resized.value = [] // Reset resized images
    
    // Update URL with campaign ID
    router.push({ path: '/campaigns', query: { id: campaignId } })
    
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
    
    // Fetch initial subtasks
    await fetchSubtasks()
    
    // Start SSE if campaign is processing/pending
    const campaign = campaigns.value.find(c => c.id === campaignId)
    if (campaign && (campaign.status === 'processing' || campaign.status === 'pending')) {
      startCampaignSSE()
    }
    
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

// Get status label
const getStatusLabel = (status) => {
  const labels = {
    'pending': 'Pending',
    'processing': 'Processing',
    'completed': 'Completed',
    'failed': 'Failed',
    'unknown': 'Unknown'
  }
  return labels[status] || status
}

// Get status class
const getStatusClass = (status) => {
  const classes = {
    'pending': 'bg-yellow-100 text-yellow-800',
    'processing': 'bg-blue-100 text-blue-800',
    'completed': 'bg-green-100 text-green-800',
    'failed': 'bg-red-100 text-red-800',
    'unknown': 'bg-gray-100 text-gray-800'
  }
  return classes[status] || classes['unknown']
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
      
    } else {
      alert(`❌ Error: ${result.error}`)
    }
  } catch (error) {
    console.error('Error deleting campaign:', error)
    alert('❌ Failed to delete campaign')
  }
}

// Image modal functions
const openImageModal = (hero) => {
  selectedImage.value = hero
  // Prevent body scroll when modal is open
  document.body.style.overflow = 'hidden'
}

const openResizedImageModal = (img) => {
  selectedImage.value = {
    url: img.url,
    product: img.product,
    market: img.aspect_ratio
  }
  document.body.style.overflow = 'hidden'
}

const openLocalizedImageModal = (img) => {
  selectedImage.value = {
    url: img.url,
    product: img.product,
    market: `${img.country} - ${img.aspect_ratio}`
  }
  document.body.style.overflow = 'hidden'
}

const closeImageModal = () => {
  selectedImage.value = null
  // Restore body scroll
  document.body.style.overflow = ''
}

// Handle ESC key to close modal
const handleKeydown = (event) => {
  if (event.key === 'Escape' && selectedImage.value) {
    closeImageModal()
  }
}

onMounted(async () => {
  await fetchCampaigns()
  
  // Start SSE for campaigns list updates (only if there are active jobs)
  const hasActiveJobs = campaigns.value.some(c => 
    c.status === 'processing' || c.status === 'pending'
  )
  if (hasActiveJobs) {
    campaignsSSE.connect()
  }
  
  // Check if there's a campaign ID in the URL query
  const campaignId = route.query.id
  if (campaignId && campaigns.value.some(c => c.id === campaignId)) {
    selectCampaign(campaignId)
  }
  
  // Add keyboard event listener for ESC key
  window.addEventListener('keydown', handleKeydown)
})

// Watch for changes in URL query
watch(() => route.query.id, (newId) => {
  if (newId && campaigns.value.some(c => c.id === newId)) {
    selectCampaign(newId)
  }
})

// Watch for tab changes to start/stop SSE
watch(activeTab, (newTab, oldTab) => {
  if ((newTab === 'heroes' || newTab === 'tasks' || newTab === 'resized' || newTab === 'localized') && selectedCampaignId.value) {
    if (newTab === 'heroes') {
      fetchHeroes()
    } else if (newTab === 'tasks') {
      // Only fetch once on initial load, SSE will handle updates
      if (Object.keys(subtasks.value).length === 0) {
        fetchSubtasks()
      }
    } else if (newTab === 'resized') {
      fetchResized()
    } else if (newTab === 'localized') {
      fetchLocalized()
    }
    
    // Start SSE if campaign is processing
    const campaign = campaigns.value.find(c => c.id === selectedCampaignId.value)
    if (campaign && (campaign.status === 'processing' || campaign.status === 'pending')) {
      startCampaignSSE()
    }
  } else if (oldTab === 'heroes' || oldTab === 'tasks' || oldTab === 'resized') {
    stopCampaignSSE()
  }
})

// Cleanup on unmount
onUnmounted(() => {
  stopCampaignSSE()
  campaignsSSE.disconnect()
  // Remove keyboard event listener
  window.removeEventListener('keydown', handleKeydown)
  // Restore body scroll in case modal was open
  document.body.style.overflow = ''
})
</script>

