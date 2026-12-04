<template>
  <div>
    <header-nav />
    <main class="main-container">
      <div class="container-btns">
        <div>
          <!-- <p id="pFeaturedItem">YOUR CART</p> -->
        </div>
        
          <!-- <div id="divGalleryController">
            <button id="btnScrollLeft" @click="scrollLeft">&lt;</button>
            <button id="btnScrollRight" @click="scrollRight">&gt;</button>
          </div> -->
      </div>
      
      <div id="divGallery" class="divGallery" v-if="cartItems.length>0">
        <div v-for="item in cartItems" :key="item.idproduct" class="gallery-item">
          <img :src="productImage" width="300px" height="300px" :alt="item.product?.title">
          <div class="gallery-item-p">
            <p>{{ item.product?.title }}</p>
            <p> Цена: {{ item.product?.cost }}</p>
            <p> Количество: {{ item.count }}</p>
          </div>
          <div>
            <button id="btnL" @click="changeCount(item, -1)">-</button>
            <button id="btnL" @click="changeCount(item, 1)">+</button>
            <button id="btnL" @click="removeItem(item)">Delete</button>
          </div>
        </div>
      </div>
      <p class="infoTotal" v-if="cartItems.length>0">TOTAL: {{ total }}</p>
      <p v-else class="infoTotal">Корзина пуста</p>

      <button id="btnCheckout" @click="checkout">CHECKOUT</button>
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
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import HeaderNav from '@/components/HeaderNav.vue'
import { useAuth } from '@/composables/useAuth'
import request from '@/utils/request'
// import productImage from '@/images/pond_cape.png'

const { user, token } = useAuth()
const router = useRouter()
const cart = ref(null)

const loadCart = async () => {
  if (!user.value) {
    router.push('/login')
    return
  }
  
  const list = await request.get('/cart')
  const found = list.find(c => c.iduser === user.value.id)
  if (found) {
    cart.value = found
    localStorage.setItem('cart_' + user.value.id, JSON.stringify(found))
  }

}

const cartItems = ref([])
const total = computed(() => {
  if (!cart.value) return 0
  var total = 0
  cartItems.value.forEach(item => {
    total += item.count * item.product.cost;
  });
  return total || 0
})

const loadItems = async () => {
  if (!cart.value) return
  const items = await request.get('/cartItem')
  cartItems.value = items.filter(i => i.idcart === cart.value.idcart)
  cartItems.value.forEach(async(item) => {
    item.product = await request.get('/product/'+item.idproduct);
    console.log(item.product);
  });

}

const changeCount = async (item, delta) => {
  // product = request.get('/product/'+item.idproduct);
  if(delta > 0 && item.product.count == 0) {
    alert("Товара нет на складе");
    loadItems();
    return;
  }
  else if(delta < 0 && item.count == 1) {
    await request.delete(`/cartitem?idCart=${item.idcart}&idProduct=${item.idproduct}`)
    localStorage.setItem('cart_' + cart.value.id, JSON.stringify(cart.value))
    loadItems()
    return;
  }

  item.product.count -= delta
  item.count += delta
  request.put(`/product/${item.idproduct}`, item.product);
  await request.put(
    `/cartitem?idCart=${item.idcart}&idProduct=${item.idproduct}`,
    {"idcart": item.idcart,"idproduct": item.idproduct, "count": item.count}
  )

  localStorage.setItem('cart_' + cart.value.id, JSON.stringify(cart.value))
  loadItems()
}

const removeItem = async (item) => {
  await request.delete(`/cartitem?idCart=${item.idcart}&idProduct=${item.idproduct}`)
  localStorage.setItem('cart_' + cart.value.id, JSON.stringify(cart.value))
  loadItems()
}

const checkout = async () => {
  if (!cart.value) return
  if(cartItems.value.length == 0) {
    return alert("Не выбраны предметы");
  }

  cart.value.status = 'ordered'
  await request.post('/order/', {
    priceall: total.value,
    dateorder: cart.value.dateorder,
    iduser: cart.value.iduser,
    status: 'ordered',
    addressdelivery: cart.value.addressdelivery,
    datedelivery: cart.value.datedelivery
  })
  const order = (await request.get('/order/')).findLast(o => o.iduser = cart.value.iduser)
  await cartItems.value.forEach(async (cartItem) => {
    request.post('/orderitem/', {
      idorder:order.idorder,
      idproduct:cartItem.idproduct,
      count:cartItem.count
    })
    await request.delete(`/cartitem?idCart=${cartItem.idcart}&idProduct=${cartItem.idproduct}`);
  });
  if(!(await request.delete('/cart/'+cart.value.idcart))) {
    return;
  }
  localStorage.removeItem('cart_' + cart.value.id)
  cart.value = null
  cartItems.value = []
  alert("Заказ оформлен");
  router.push('/orders')
}

onMounted(async () => {
  await loadCart()
  await loadItems()
})
</script>

<style scoped>
*:not(a) {
  color: black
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
#btnCheckout {
  margin-left: 10px;
  margin-bottom: 10px;
  border-radius: 15px;
  border-style: none;
  height: 50px;
  width: 300px;
  color: green;
  background-color: white;
}
#btnL {
  width: 50px;
  height: 20px;
  border-style: none;
  border-radius: 10px;
  background-color: #87E464;
  margin-inline: 5px;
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

/* new css for cartitems */

#divGalleryController {
  padding: 0;
  display: inline;
  border-style: none;
  border-radius: 20px;
  background-color: white;
  padding: 10px;
  font-family: 'Franklin Gothic Medium', 'Arial Narrow', Arial, sans-serif;
  font-size: 17px;
}
#divGalleryController > button {
  border: none;
  border-radius: 60px;
  background-color: #87E464;
}
.divGallery {
  height: 430px;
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
  padding-left: 5px;

  /* margin-bottom: 10px; */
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

.infoTotal {
  margin: 10px;
  padding: 5px;
  background-color: white;
  border-style: none;
  width: 200px;
  border-radius: 15px;
}
</style>
