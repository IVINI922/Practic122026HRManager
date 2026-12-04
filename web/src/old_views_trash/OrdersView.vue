<template>
  <div>
    <header-nav />
    <main class="main-container">
      <div class="container-btns">
        <div>
        </div>
      </div>
      <div v-if="orders.length">
        <div v-for="order in orders" :key="order.idorder" class="container-order">
          <p>Заказ {{ order.idorder }} - ({{ order.priceall }})</p>
          <div class="container-product">
            <div v-for="item in orderItems.filter(o => o.idorder === order.idorder)" :key="item.idproduct" class="gallery-item">
              <img :src="productImage" width="300px" height="300px" :alt="item.product?.title">
              <div class="gallery-item-p">
                <p>{{ item.product?.title }}</p> <br>
                <p> Цена: {{ item.product?.cost }}</p> <br> 
                <p> Количество: {{ item.count }}</p> <br>
              </div>
            </div>
          </div>
        </div>
      </div>
      <p v-else>Заказов пока нет</p>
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
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import HeaderNav from '@/components/HeaderNav.vue'
import { useAuth } from '@/composables/useAuth'
import request from '@/utils/request'
// import productImage from '@/images/pond_cape.png'

const { user } = useAuth()
const router = useRouter()
const orders = ref([])
const orderItems = ref([])

const loadOrders = async () => {
  if (!user.value) {
    router.push('/login')
    return
  }
  orders.value = await request.get('/order/')
  orderItems.value = await request.get('/orderItem')
  orderItems.value.forEach(async(item) => {
    item.product = await request.get('/product/'+item.idproduct);
  });
  console.log(orderItems)
  
}

onMounted(loadOrders)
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
.container-order {
  background-color: white;
  margin-bottom: 10px;
  padding: 10px;
  border: black solid 2px;
  border-radius: 20px;
}
.container-order > p {
  margin-left: 10px;
}
.container-product {
  display: flex;
}
.container-product > div {
  display: block;
}
.container-product > div > div {
  display: flex;
  align-items: center;
  font-family: 'Franklin Gothic Medium', 'Arial Narrow', Arial, sans-serif;
  font-size: 17px;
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



.gallery-item {
  display: inline;
  border-radius: 20px;
  background-color: white;
  padding-left: 5px;
  margin-right: 5px;
  border: solid black 2px;

  /* margin-bottom: 10px; */
}
.gallery-item > img {
  display: block;
}
.gallery-item-p {
  display: inline-block;
}
.gallery-item-p > p {
  display: block;
  margin: 10px;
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
</style>
