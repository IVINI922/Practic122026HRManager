<template>
  <div>
    <header-nav />
    <div class="product-form">
      <input v-model="idProduct" hidden type="number"/>
      <p>Имя</p>
      <input v-model="nameProduct" type="text" ><br>
      <p>Цена</p>
      <input v-model="costProduct" type="number" ><br>
      <p>Количество</p>
      <input v-model="countProduct" type="number" ><br>
      <p>Категория</p>
      <select v-model="categoryProduct" id="selectHeader">
        <option selected v-for="category in categories" :key="category.idcategory" :value="category.idcategory">{{ category.name }}</option>
      </select> <br>
      <button v-text="'Создать'" @click="createProduct()"/>
      <button v-text="'Редактировать'" @click="updateProduct()"/>
      <button v-text="'Удалить'" @click="deleteProduct()"/>
    </div>
    <main class="main-container">
      <div class="container-btns">
        <div id="divGalleryController">
          <button id="btnScrollLeft" @click="scrollLeft">&lt;</button>
          <button id="btnScrollRight" @click="scrollRight">&gt;</button>
        </div>
      </div>
      <div id="divGallery" class="divGallery">
        <div v-for="product in filteredProducts" :key="product.idproduct" class="gallery-item" @click="selectProduct(product)" >
          <img :src="productImage" width="300px" height="300px" :alt="product.title">
          <div class="gallery-item-p">
            <p>{{ product.title }}</p>
            <p>{{ product.cost }}</p>
            <p>{{ product.count }}</p>
          </div>
        </div>
      </div>
      <div class="container-about">
        <img src="../images/about_copenothing.png" alt="">
        <div>
          <h2>ABOUT <span style="color: #87E464;">COPENOTHING</span></h2>
          <p>Are you ready for COPE? Our team has worked hard to create a unique merch for pepe & pndc holders. All our products are manufactured using the most modern technologies and high-quality materials. They are not only stylish and unique, but also comfortable to use.</p>
        </div>
      </div>
      <div class="container-btns">
        <div>
          <p id="pFeaturedItem">HOW TO BUY</p>
        </div>
        <div id="divGalleryController">
          <button id="btnScrollLeft1" @click="scrollLeft1">&lt;</button>
          <button id="btnScrollRight1" @click="scrollRight1">&gt;</button>
        </div>
      </div>
      <div id="divGallery1" class="divGallery">
        <img src="../images/card--guide--select.png" alt="">
        <img src="../images/card--guide--add.png" alt="">
        <img src="../images/card--guide--connectWallet.png" alt="">
        <img src="../images/card--guide--payment.png" alt="">
        <img src="../images/card--guide--shopNow.png" alt="">
      </div>
      <div class="container-about">
        <img src="../images/miner.png" alt="">
        <div>
          <h2>ABOUT <span style="color: #87E464;"></span></h2>
          <p>PNDC it's a token drived by early adopters of PEPE which according to the Pauly0x (founder) will change the game once and for all!</p>
        </div>
      </div>
    </main>
    <footer>
      <div>
        <div><img src="../images/about_copenothing.png" alt=""></div>
        <div><img src="../images/footer_right.png" alt=""></div>
      </div>
      <div id="footerBottom">
        <a href="">COPYRIGHT 2023 COPENOTHING. ALL RIGHTS RESERVED</a>
        <a href="">TERMS OF SERVICE</a>
        <a href="">PRIVACY POLICY</a>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import HeaderNav from '@/components/HeaderNav.vue'
import { useAuth } from '@/composables/useAuth'
import request from '@/utils/request'
// import productImage from '@/images/pond_cape.png'

const { user, token } = useAuth()
const router = useRouter()

const idProduct = ref(0)
const nameProduct = ref('')
const countProduct = ref(0)
const costProduct = ref(0)
const categoryProduct = ref(0)
const products = ref([])
const categories = ref([])



const loadProducts = async () => {
  try {
    const [productsRes, categoriesRes] = await Promise.all([
      request.get('/product'),
      request.get('/category')
    ])
    products.value = productsRes
    categories.value = categoriesRes
  } catch (e) {
    products.value = []
    categories.value = []
  }
}

const filteredProducts = computed(() => {
  if (categoryProduct.value === 0) return products.value
  return products.value
})

// const productImageSrc = (product) => {
//   if (product.image && product.image.length > 0) {
//     const bytes = new Uint8Array(product.image)
//     let type = 'image/png'
//     if (bytes[0] === 0xFF && bytes[1] === 0xD8) type = 'image/jpeg'
//     return 'data:' + type + ';base64,' + btoa(String.fromCharCode.apply(null, bytes))
//   }
//   return '../images/product.png'
// }

const selectProduct = async (product) => {
  idProduct.value = product.idproduct;
  nameProduct.value = product.title;
  costProduct.value = product.cost;
  countProduct.value = product.count;
  categoryProduct.value = product.idcategory;
}

const createProduct = async() => {
  if(nameProduct.value == "") {
    return alert("Не заполнено");
  }
  if(costProduct.value <= 0 || costProduct.value > 1000000000 || countProduct.value < 0) {
    return alert("Неправильно заполнено");
  }
  await request.post('/product', {
    title: nameProduct.value,
    cost: costProduct.value,
    count: countProduct.value,
    image: '',
    description: '',
    status: 'active',
    idcategory: categoryProduct.value,
  })
  loadProducts()
}
const updateProduct = async() => {
  
  if(nameProduct.value == "") {
    return alert("Не заполнено");
  }
  if(costProduct.value <= 0 || costProduct.value > 1000000000 || countProduct.value < 0) {
    return alert("Неправильно заполнено");
  }
  await request.put('/product/'+idProduct.value, {
    title: nameProduct.value,
    cost: costProduct.value,
    count: countProduct.value,
    image: '',
    description: '',
    status: 'active',
    idcategory: categoryProduct.value,
  })
  loadProducts()
}
const deleteProduct = async() => {
  try {
    await request.delete('/product/'+idProduct.value)
  } 
  catch {
    alert('Нельзя удалить')
  }
  loadProducts()
}

const getOrCreateCart = async () => {
  if (!user.value) return null
  let cart = await findCartByUser(user.value.id)
  if (!cart) {
    cart = await request.post('/cart', {
      priceall: 0,
      dateorder: new Date().toISOString(),
      iduser: user.value.id,
      status: 'active',
      addressdelivery: '',
      datedelivery: new Date().toISOString()
    })
    localStorage.setItem('cart_' + cart.id, JSON.stringify(cart))
  }
  return cart
}

const findCartItem = async(idcart, idproduct) => {
  const cartItem = (await request.get('/cartitem/')).find(c => c.idcart === idcart && c.idproduct === idproduct);
  return cartItem;
}

const findCartByUser = async (idUser) => {
  if (!idUser) return null
  try {
    return (await request.get('/cart')).find(c => c.iduser === idUser) || null
  } catch {
    return null
  }
}

const scrollLeft = () => {
  const gallery = document.getElementById('divGallery')
  if (gallery) gallery.scrollLeft -= gallery.clientWidth
}

const scrollRight = () => {
  const gallery = document.getElementById('divGallery')
  if (gallery) gallery.scrollLeft += gallery.clientWidth
}

const scrollLeft1 = () => {
  const gallery = document.getElementById('divGallery1')
  if (gallery) gallery.scrollLeft -= gallery.clientWidth
}

const scrollRight1 = () => {
  const gallery = document.getElementById('divGallery1')
  if (gallery) gallery.scrollLeft += gallery.clientWidth
}

loadProducts()
</script>

<style scoped>

*:not(a) {
  color: black
}
.product-form {
  margin: 10px;
  margin-bottom: 50px;
  display: block;
}
.product-form >  p, a, button {
  font-family: 'Franklin Gothic Medium', 'Arial Narrow', Arial, sans-serif;
  font-size: 20px;
}
.product-form > input, button {
  border: none;
  border-radius: 10px;
  height: 40px;
  font-size: 20px;
  font-family: 'Franklin Gothic Medium', 'Arial Narrow', Arial, sans-serif;
}
.product-form > button {
  margin:5px;
  margin-top:10px;
}

.main-container {
  background-color: #87E464;
  padding: 0;
  margin: 0;
}
.container-btns {
  margin-top: 12px;
  display: flex;
  justify-content: space-between;
}
.container-btns > div > a > button {
  background-color: white;
  border-style: none;
  border-radius: 20px;
  height: 50px;
  font-size: 17px;
  font-family: 'Franklin Gothic Medium', 'Arial Narrow', Arial, sans-serif;
}
.container-btns > div > a > button:hover {
  background-color: gray;
}
#imgAva {
  background-size: cover;
  width: 100%;
}
#linkAva {
  height: 50px;
}
#pFeaturedItem {
  display: inline;
  justify-content: left;
  border-radius: 20px;
  background-color: white;
  padding: 10px;
  font-family: 'Franklin Gothic Medium', 'Arial Narrow', Arial, sans-serif;
}
#selectHeader {
  display: inline;
  border-style: none;
  justify-content: left;
  border-radius: 20px;
  background-color: white;
  padding: 10px;
  font-family: 'Franklin Gothic Medium', 'Arial Narrow', Arial, sans-serif;
  font-size: 20px;
}
#divGalleryController {
  padding: 0;
  display: inline;
  border-style: none;
  border-radius: 20px;
  background-color: white;
  padding: 10px;
  font-family: 'Franklin Gothic Medium', 'Arial Narrow', Arial, sans-serif;
  font-size: 17px;
  margin-left: 10px
}
#divGalleryController > button {
  height:30px;
  border: none;
  border-radius: 60px;
  background-color: #87E464;
}
.divGallery {
  height: 400px;
  scroll-behavior: smooth;
  display: flex;
  overflow-x: auto;
  white-space: nowrap;
  scrollbar-width: none;
  padding: 10px;
  gap: 10px;
}
.gallery-item {
  display: inline;
  border-radius: 20px;
  background-color: white;
  padding: 10px;
  margin-bottom: -10px;
}
.gallery-item > img {
  display: block;
}
.gallery-item-p {
  display: inline-block;
}
.gallery-item-p > p {
  font-family: 'Franklin Gothic Medium', 'Arial Narrow', Arial, sans-serif;
  font-size: 17px;
}
.gallery-item > a {
  display: inline-block;
  width: 70px;
  height: 70px;
  border-radius: 50px;
  border-style: none;
  background-color: #87E464;
  margin-left: 50%;
}
.gallery-item > a > img {
  display: block;
  margin: 25px;
}
.container-about {
  justify-content: flex-end;
  display: flex;
  width: 98%;
  border-radius: 25px;
  margin: 5px;
  background-color: white;
  padding: 10px;
}
.container-about > div {
  font-family: 'Franklin Gothic Medium', 'Arial Narrow', Arial, sans-serif;
  font-size: 22px;
  margin-left: auto;
  margin-right: auto;
  margin-top: auto;
  margin-bottom: auto;
  width: 400px;
}
footer {
  border-radius: 25px;
  background-color: white;
  padding: 10px;
}
footer > div {
  display: flex;
}
#footerBottom {
  display: block;
}
#footerBottom > a {
  margin-inline: 20px;
}
a {
  text-decoration: none;
}


</style>

